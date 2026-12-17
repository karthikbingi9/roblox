"""Constrained local model output and a finite offline sample collection."""

import json
import random
import re
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, TypedDict

from .scene import places


class Script(TypedDict):
    title: str
    cast: list[str]
    place: str
    lines: list[str]


def read(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf8"))


def write(path: str | Path, obj: Any) -> None:
    path = Path(path)
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(obj, indent=2), encoding="utf8")
    tmp.replace(path)


def check(story: Script, history: list[Script] | tuple[Script, ...] = ()) -> list[list]:
    if (
        not isinstance(story, dict)
        or set(story) != {"title", "cast", "place", "lines"}
        or not isinstance(story["cast"], list)
        or not isinstance(story["title"], str)
        or not all(isinstance(c, str) for c in story["cast"])
    ):
        raise ValueError("expected title, place, cast and lines")
    cast = read("config/cast.json")
    if (
        not isinstance(story["place"], str)
        or story["place"] not in places
        or len(story["cast"]) != 2
        or len(set(story["cast"])) != 2
        or not all(k in cast for k in story["cast"])
    ):
        raise ValueError("unknown location or cast")
    lines = story["lines"]
    if (
        not isinstance(lines, list)
        or not 10 <= len(lines) <= 16
        or not 1 <= len(story["title"]) <= 80
    ):
        raise ValueError("need a title and 10 to 16 alternating lines")
    for line in [story["title"], *lines]:
        if (
            not isinstance(line, str)
            or not re.search("[A-Za-z]", line)
            or not re.fullmatch(r"[A-Za-z0-9 ,.!?'-]{1,105}", line)
            or not 1 <= len(line.split()) <= 17
            or max(map(len, line.split())) > 17
        ):
            raise ValueError("use short English lines without markup")
    if (
        len(lines[0].split()) > 5
        or len(set(lines)) != len(lines)
        or not 65 <= len(" ".join(lines).split()) <= 125
    ):
        raise ValueError("need a brief hook and 65-125 words without repeated lines")
    for old in history:
        if (
            old["title"].lower() == story["title"].lower()
            or similarity(old["lines"][-1], lines[-1]) > 0.8
            or similarity(" ".join(old["lines"]), " ".join(lines)) > 0.68
        ):
            raise ValueError("repeated story or punchline")
        if similarity(old["lines"][0], lines[0]) == 1 or overlap(old, story) > 0.62:
            raise ValueError("recycled hook or dialogue")
    profiles = [cast[k] for k in story["cast"]]
    for role, voice, pitch, *colors, style, size, energy in profiles:
        if (
            voice not in ("slt", "rms", "awb")
            or not 0.75 <= pitch <= 1.35
            or not 0.9 <= size <= 1.1
            or not 0.35 <= energy <= 1.5
            or style not in range(4)
            or len(colors) != 3
            or not all(re.fullmatch("[0-9a-fA-F]{6}", x) for x in colors)
        ):
            raise ValueError("invalid actor profile")
    return profiles


def overlap(a, b):
    def phrases(s):
        words = re.findall("[a-z0-9]+", " ".join(s["lines"]).lower())
        return set(zip(words, words[1:], words[2:]))

    x, y = phrases(a), phrases(b)
    return len(x & y) / max(1, min(len(x), len(y)))


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(
        None, re.findall("[a-z0-9]+", a.lower()), re.findall("[a-z0-9]+", b.lower()), autojunk=False
    ).ratio()


def feedback_summary() -> list[dict]:
    path = Path("output/feedback.json")
    if not path.exists() or path.stat().st_size > 65536:
        return []
    rows = read(path)
    if not isinstance(rows, list):
        return []
    result = []
    for row in rows[:20]:
        if not isinstance(row, dict) or not isinstance(row.get("stats"), dict):
            continue
        title = row.get("title")
        if not isinstance(title, str) or not re.fullmatch(r"[A-Za-z0-9 ,.!?'-]{1,80}", title):
            continue
        counts = {
            k: int(v)
            for k, v in row["stats"].items()
            if k in ("viewCount", "likeCount", "commentCount")
            and re.fullmatch(r"[0-9]{1,18}", str(v))
        }
        if counts:
            result.append(dict(title=title, stats=counts))
    return result


def plan(cfg: dict, history: list[Script], idea: str | None = None) -> Script:
    if not cfg["model"]:
        for s in read("examples/stories.json"):
            if idea and not (
                ("principal" in idea.lower() and s["place"] == "school")
                or s["title"].lower() == idea.lower()
            ):
                continue
            try:
                check(s, history)
            except ValueError:
                continue
            return s
        raise ValueError("For new ideas configure a local Ollama model or supply --script FILE")
    recent = [(s["title"], s["lines"][-1], s["cast"]) for s in history[-12:]]
    prompt = Path("config/prompt.txt").read_text() + json.dumps(
        dict(
            idea=idea,
            avoid=recent,
            places=places,
            actors={k: v[0] for k, v in read("config/cast.json").items()},
            feedback=feedback_summary(),
        )
    )
    options = []
    for _ in range(cfg["candidates"]):
        body = json.dumps(
            dict(
                model=cfg["model"],
                prompt=prompt,
                stream=False,
                format="json",
                options={
                    "temperature": 0.87,
                    "seed": random.randrange(10000000),
                    "num_predict": 650,
                },
            )
        ).encode()
        with urllib.request.urlopen("http://127.0.0.1:11434/api/generate", body, timeout=150) as r:
            response = json.loads(r.read(65536))["response"]
        try:
            s = json.loads(response)
            check(s, history + [x[1] for x in options])
        except (ValueError, KeyError, TypeError):
            prompt += "\nReturn a distinct valid episode with the required fields."
            continue
        rank = 10 - abs(len(" ".join(s["lines"]).split()) - 88) / 10 - len(s["lines"][0].split())
        rank += min(3, sum("?" in x for x in s["lines"])) - sum(
            c in str(recent[-2:]) for c in s["cast"]
        )
        rank -= sum(s["place"] == old["place"] for old in history[-4:])
        rank += min(
            2, len(set(s["lines"][0].lower().split()) & set(s["lines"][-1].lower().split()))
        )
        rank -= max(0, len(s["lines"][-1].split()) - 9) * 0.3
        options.append((rank, s))
    if not options:
        raise ValueError("model returned no valid script")
    return max(options, key=lambda pair: pair[0])[1]
