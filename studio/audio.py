"""Derive edit, facial and caption clocks from the rendered voice samples."""

import wave

import numpy as np

from .voice import RATE, align, synthesize
from .voice import speak as speak


def stamp(t):
    cs = round(t * 100)
    return f"0:{cs // 6000:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def caption_text(board, w, h, margin=0.22):
    height = 1920 if w < h else 1080
    size = 72 if w < h else 61
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {1080 if w < h else 1920}
PlayResY: {height}
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00201615,&H80000000,-1,0,0,0,100,100,0,0,1,7,4,2,75,75,{int(height * margin)},1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    srt = []

    def clock(t):
        ms = round(t * 1000)
        return f"00:{ms // 60000:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

    for a in board:
        words = a["text"].split()
        edges = [a["start"] + t for t in a["words"]] + [a["stop"]]
        groups = [0]
        for j in range(1, len(words)):
            if len(" ".join(words[groups[-1] : j + 1])) > 17:
                groups.append(j)
        groups.append(len(words))
        color = "45E5FF" if a["side"] == -1 else "C0FF62"
        for left, right in zip(groups, groups[1:]):
            srt.extend(
                [
                    str(len(srt) // 4 + 1),
                    clock(edges[left]) + " --> " + clock(edges[right]),
                    " ".join(words[left:right]),
                    "",
                ]
            )
            for j in range(left, right):
                head += f"Dialogue: 0,{stamp(edges[j])},{stamp(edges[j + 1])},Main,,0,0,0,,"
                head += (
                    " ".join(
                        (
                            r"{\c&H"
                            + color
                            + r"&\fscx107\fscy107\t(0,100,\fscx100\fscy100)}"
                            + words[i].upper()
                            + r"{\r}"
                        )
                        if i == j
                        else words[i].upper()
                        for i in range(left, right)
                    )
                    + "\n"
                )
    return head, "\n".join(srt)


def tone(track, t, f, length, gain, bend=0):
    i = int(t * RATE)
    out = track[i : i + int(length * RATE)]
    x = np.arange(len(out)) / RATE
    out += (
        gain
        * np.sin(2 * np.pi * (f * x + bend * x * x))
        * np.exp(-4 * x / length)
        * np.minimum(1, x * 120)
    )


def produce(folder, story, cast, w, h, fps, cfg=None):
    cfg = cfg or {}
    lines = story["lines"]
    moods = [
        "dry"
        if i == len(lines) - 1
        else "shock"
        if "!" in text
        else "doubt"
        if "?" in text
        else "angry"
        if i in (5, 8)
        else "happy"
        for i, text in enumerate(lines)
    ]
    takes = synthesize(folder, story, cast, moods, cfg.get("voice", "flite"))
    voices = [take[0] for take in takes]
    board = []
    for i, (text, (speech, phones, name, hit)) in enumerate(zip(lines, takes)):
        mood = moods[i]
        shot = (
            "wide"
            if i == 0
            else "zoom"
            if i == len(lines) - 1
            else "reaction"
            if i == len(lines) - 2 or mood == "shock"
            else "shoulder"
            if mood == "doubt" and len(text) > 28
            else "close"
            if len(text) < 32
            else "medium"
        )
        if i and shot == board[-1]["shot"] and shot != "reaction":
            shot = "medium" if shot != "medium" else "close"
        action = (
            "jump"
            if shot == "wide" and mood == "shock"
            else "shrug"
            if mood == "doubt"
            else "point"
            if mood == "angry"
            else "turn"
            if mood == "dry"
            else "wave"
            if i % 3
            else "idle"
        )
        board.append(
            dict(
                text=text,
                actor=story["cast"][i % 2],
                voice=name,
                cacheHit=hit,
                side=2 * (i % 2) - 1,
                emotion=mood,
                shot=shot,
                action=action,
                **align(text, speech, phones),
            )
        )
    if story["place"] == "beach":
        for j, cue in enumerate(board):
            if "take off your flippers" in cue["text"].lower():
                for k, beat in enumerate(board):
                    beat["fins"] = "worn" if k <= j else "dropped"
                cue["shot"] = "insert"
                break
    minimum, maximum = cfg.get("minDuration", 30), cfg.get("maxDuration", 60)
    gap = max(0.18, (minimum + 0.12 - sum(map(len, voices)) / RATE) / len(lines))
    if gap > 1:
        raise ValueError("add dialogue")
    t = 0.055
    for i, (a, voice) in enumerate(zip(board, voices)):
        end = t + len(voice) / RATE
        pause = (
            0.42
            if i == len(lines) - 2
            else 0.36
            if i == len(lines) - 1
            else 0.1
            if a["shot"] == "reaction"
            else 0
        )
        a.update(start=t, stop=end, end=end + gap + pause)
        t = a["end"]
    if t > maximum:
        raise ValueError("shorten script")
    frames = int(np.ceil(t * fps))
    audio = np.zeros(round(frames * RATE / fps))
    key = {"beach": 1.12, "fantasy": 1.335, "bedroom": 0.84, "restaurant": 0.94}.get(
        story["place"], 1
    )
    for i in range(int(t / 0.375)):
        f = (
            key
            * [196, 294, 392, 494, 220, 330, 440, 523, 175, 262, 349, 440, 165, 247, 330, 392][
                i % 16
            ]
        )
        tone(audio, i * 0.375, f, 0.37, 0.026)
        if i % 4 == 0:
            tone(audio, i * 0.375, f / 2, 1.1, 0.036)
    times = np.arange(len(audio)) / RATE
    edges = [(0.0, 1.0)]
    for a in board:
        edges.extend([(a["start"], 0.36), (a["stop"], 0.36), (a["stop"] + 0.09, 1.0)])
    audio *= np.interp(times, *zip(*edges))
    for a, v in zip(board, voices):
        i = round(a["start"] * RATE)
        audio[i : i + len(v)] += v
        if a["shot"] == "zoom":
            tone(audio, a["start"], 165, 0.48, 0.085, -145)
        if a["emotion"] == "shock":
            tone(audio, a["stop"], 430, 0.29, 0.065, 970)
    tone(audio, board[-1]["stop"], 650, 0.4, 0.065, 230)
    with wave.open(str(folder / "mix.wav"), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", ""))
        out.writeframes((audio * 28400 / max(1, abs(audio).max())).astype("<i2").tobytes())
    for file, content in zip(
        ["edit.ass", "edit.srt"], caption_text(board, w, h, cfg.get("margin", 0.22))
    ):
        (folder / file).write_text(content, encoding="utf8")
    return board, frames
