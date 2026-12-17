"""Run once from the Blockstage root using Python 3.11–3.14."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def setup():
    os.chdir(ROOT)
    if not (ROOT / "studio/story.py").is_file():
        raise SystemExit("Save this script beside run.py in the Blockstage checkout.")
    if not (3, 11) <= sys.version_info[:2] < (3, 15):
        raise SystemExit("Use Python 3.11 to 3.14.")
    windows = os.name == "nt"
    python = ".venv/Scripts/python.exe" if windows else ".venv/bin/python"
    if not Path(python).exists():
        installer = (
            ["powershell.exe", "-NoProfile", "-File", "install.ps1"]
            if windows
            else ["bash", "install.sh"]
        )
        subprocess.run(
            installer, check=True, env=dict(os.environ, PYTHON=sys.executable)
        )
    subprocess.run([python, "run.py", "--doctor"], check=True)
    subprocess.run([python, "agents.py", "antigravity"], check=True)
    Path("output").mkdir(exist_ok=True)
    print(f"""
Paste the following into the Antigravity App conversation for this local project.

/automation Create one recurring local automation named Blockstage Daily in this
workspace. Use custom cron CRON_TZ=Asia/Kolkata 0 2,5,7 * * * every day.
If it already exists, update it instead of creating a duplicate.
For each trigger use the same persistent checkout at {ROOT}.
Read AGENTS.md, config/prompt.txt, config/cast.json and examples/stories.json.
Use master-orchestrator and story-writer. Review the latest 12 output/*/story.json
files to avoid repeated ideas. Write ONE new original script in the example JSON
format to output/next.json, replacing only that temporary script. Use supported
places from studio/scene.py. Do not reuse an example or copyrighted characters.
From the checkout root run exactly:
{python} run.py --script output/next.json --device auto
If validation fails BEFORE a job ID is issued, correct the script once and retry.
If a job ID was issued, never start a second job for this trigger.
Read the job quality.json, confirm passed, and report title, final.mp4 path,
score and failed checks. On errors report the job ID and stop.
Never publish, access credentials, edit source files or start another scheduler.
""")


if __name__ == "__main__":
    setup()
