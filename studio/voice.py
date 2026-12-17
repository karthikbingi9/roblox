"""Local synthesis backends. Cache only numeric samples and timing data."""

import hashlib
import json
import os
import subprocess as sp
import tempfile
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

from .models import FILES, verify
from .story import read

RATE = 24000
lock = threading.Lock()
PACE = {"dry": 0.94, "happy": 1.02, "doubt": 0.98, "angry": 1.05, "shock": 1.09}


def normalize(x):
    voiced = np.flatnonzero(abs(x) > 0.009)
    if len(voiced) < 100 or not np.isfinite(x).all():
        raise ValueError("empty voice")
    start = max(0, int(voiced[0]) - 720)
    x = x[start : voiced[-1] + 1300]
    return np.tanh(x * 0.14 / max(0.001, np.sqrt(np.mean(x * x)))) * 0.81, start / RATE


def speak(folder, text, profile, mood):
    voice, pitch = profile[1:3]
    if voice not in ("slt", "rms", "awb"):
        raise ValueError("unknown voice")
    pitch *= {"shock": 1.06, "angry": 0.95, "doubt": 1.03, "dry": 0.96, "happy": 1}[mood]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        (Path(tmp) / "words.txt").write_text(text, encoding="utf8")
        data = sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"flite=textfile=words.txt:voice={voice}",
                "-af",
                f"aresample={RATE},asetrate={int(RATE * pitch)},aresample={RATE},atempo={PACE[mood] / pitch},highpass=f=85",
                "-f",
                "f32le",
                "-",
            ],
            cwd=tmp,
            timeout=30,
        )
    return normalize(np.frombuffer(data, "<f4"))[0]


@lru_cache
def neural():
    import onnxruntime as rt
    from kokoro_onnx import Kokoro

    model, voices = verify()
    opts = rt.SessionOptions()
    opts.intra_op_num_threads = min(4, os.cpu_count() or 1)
    engine = Kokoro.from_session(
        rt.InferenceSession(model, sess_options=opts, providers=["CPUExecutionProvider"]), voices
    )
    if not engine.has_timings:
        raise RuntimeError("Missing model durations")
    return engine


def kokoro(text, voice, mood):
    # eSpeak has global language state. Serialize phonemization only.
    with lock:
        engine = neural()
        ipa = engine.tokenizer.phonemize(text, "en-gb" if voice.startswith("b") else "en-us")
    audio, rate, times = engine.create_timed(ipa, voice, speed=0.92 * PACE[mood], is_phonemes=True)
    if rate != RATE or not times:
        raise ValueError("neural alignment unavailable")
    samples, trim = normalize(audio)
    phones = [
        (p.phoneme, max(0, p.start - trim), min(len(samples) / RATE, p.end - trim))
        for p in times
        if p.end > trim and p.start - trim < len(samples) / RATE
    ]
    return samples, phones


def synthesize(folder, story, cast, moods, provider):
    if provider not in ("kokoro", "flite"):
        raise ValueError("unknown voice provider")
    neural_mode = provider == "kokoro"
    voices = read("config/voices.json") if neural_mode else {}
    if neural_mode:
        verify()
    root = (
        folder.parent / "voice-cache" if folder.parent.name == "output" else folder / "voice-cache"
    )
    root.mkdir(exist_ok=True)

    def line(i):
        actor = story["cast"][i % 2]
        profile = cast[i % 2]
        name = voices[actor] if neural_mode else profile[1]
        mood, text = moods[i], story["lines"][i]
        key = hashlib.sha256(
            json.dumps(
                [4, provider, name, profile, mood, text, FILES if neural_mode else None]
            ).encode()
        ).hexdigest()
        path = root / (key + ".npz")
        if path.is_file():
            try:
                with np.load(path, allow_pickle=False) as f:
                    samples, marks = f["samples"], str(f["marks"])
                    if (
                        str(f["checksum"])
                        == hashlib.sha256(samples.tobytes() + marks.encode()).hexdigest()
                    ):
                        return samples, json.loads(marks), name, True
            except (ValueError, OSError, KeyError, EOFError, zipfile.BadZipFile):
                pass
        samples, phones = (
            kokoro(text, name, mood) if neural_mode else (speak(folder, text, profile, mood), [])
        )
        marks = json.dumps(phones)
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            file = Path(tmp) / "voice.npz"
            np.savez(
                file,
                samples=samples,
                marks=marks,
                checksum=hashlib.sha256(samples.tobytes() + marks.encode()).hexdigest(),
            )
            file.replace(path)
        return samples, phones, name, False

    with ThreadPoolExecutor(max_workers=min(os.cpu_count() or 1, 2 if neural_mode else 4)) as pool:
        return list(pool.map(line, range(len(moods))))


def align(text, x, phones):
    blocks = np.pad(x, (0, -len(x) % 480)).reshape(-1, 480)
    mouth = np.clip(np.sqrt(np.mean(blocks**2, axis=1)) * 5, 0, 1)
    shapes = np.ones((len(mouth), 2))
    starts = [0.0]
    for phone, start, end in phones:
        if phone == " ":
            starts.append(end)
            continue
        if phone in "ˈˌː.!?,":
            continue
        shape = (
            (0.83, 0.04)
            if phone in "mbp"
            else (0.52, 1.05)
            if phone in "ʊuoɔw"
            else (1.22, 0.51)
            if phone in "fvsziɪ"
            else (1, 1.16)
        )
        shapes[round(start * 50) : round(end * 50)] = shape
    for i in (0, 1):
        shapes[:, i] = np.convolve(
            np.pad(shapes[:, i], 1, mode="edge"), [0.16, 0.68, 0.16], "valid"
        )
    words = text.split()
    exact = (
        len(starts) == len(words)
        and bool(phones)
        and all(b > a for a, b in zip(starts, starts[1:]))
    )
    if not exact:
        # Respect actual speech pauses even if normalization splits a contraction.
        weights = np.maximum(0.06, mouth) ** 0.5
        lengths = np.array([len(word.strip(".,!?")) + 1 for word in words])
        targets = np.cumsum(lengths)[:-1] / sum(lengths) * sum(weights)
        starts = [0.0, *(np.searchsorted(np.cumsum(weights), targets) / 50).tolist()]
    return dict(
        mouth=mouth.round(3).tolist(),
        visemes=shapes.round(2).tolist(),
        words=starts,
        alignment="phones" if exact else "energy",
        phones=phones,
    )
