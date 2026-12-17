"""Install project-local skill copies without overwriting unrelated skills."""

import shutil
import sys
from pathlib import Path

root = (
    Path(
        {"claude": ".claude", "gemini": ".gemini", "codex": ".agents", "antigravity": ".agents"}[
            sys.argv[1]
        ]
    )
    / "skills"
)
for skill in Path("skills").iterdir():
    target = root / skill.name
    if target.exists():
        if (target / "SKILL.md").read_bytes() == (skill / "SKILL.md").read_bytes():
            continue
        raise FileExistsError(target)
    shutil.copytree(skill, target)
