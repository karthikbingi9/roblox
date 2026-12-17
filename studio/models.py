"""Fetch only the pinned upstream export with duration outputs."""

import hashlib
import tempfile
import urllib.request
from functools import lru_cache
from pathlib import Path

ROOT = Path("models")
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
FILES = {
    "kokoro-v1.0.onnx": (
        "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
        325505369,
    ),
    "voices-v1.0.bin": (
        "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
        28214398,
    ),
}


def valid(path, spec):
    digest, size = spec
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest


@lru_cache
def verify():
    if not all(valid(ROOT / name, spec) for name, spec in FILES.items()):
        raise ValueError("Missing or invalid voice files. Run python -m studio.models")
    return tuple(str(ROOT / name) for name in FILES)


def download():
    ROOT.mkdir(exist_ok=True)
    for name, spec in FILES.items():
        target = ROOT / name
        if valid(target, spec):
            continue
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp) / name
            with urllib.request.urlopen(BASE + name, timeout=90) as source, path.open("wb") as out:
                while block := source.read(1048576):
                    if out.tell() + len(block) > spec[1]:
                        raise ValueError("Unexpected file size")
                    out.write(block)
            if not valid(path, spec):
                raise ValueError("Untrusted model bytes")
            path.replace(target)
    print("Verified", *verify())


if __name__ == "__main__":
    download()
