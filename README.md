# Blockstage

Blockstage creates short English comedies with two articulated 3D characters. Give it a script, choose from eight supplied examples, or connect a local text model. It generates dialogue, cameras, facial motion, music, word highlights, a caption file and a checked MP4. The characters and sets use original procedural geometry. No game account or client is needed.

**Release status** • Single-host Linux review build. The [five episode review](QUALITY_REPORT.md) covers the quality limits. Publishing is off. Keep a human review step.

## Install and render

Use a fresh checkout on Ubuntu 24.04 with Python 3.12, Git, apt access and a working OpenGL or Mesa driver. The neural option downloads approximately 354 MB of model data and installs Python packages. Read the [voice notes](docs/assets.md) first.

```bash
git clone --branch improve/blockstage-production https://github.com/karthikbingi9/roblox.git
cd roblox
bash install.sh --voice
source .venv/bin/activate
python run.py --doctor --voice kokoro
python run.py --generate --voice kokoro
python run.py --status
```

Open the logged `output/JOB/final.mp4`. The default format is portrait H.264/AAC, 1080 × 1920, 30 fps and 30–60 seconds. For the lighter Flite setup, run `bash install.sh` and omit the voice flag. Use `--skip-system` on a provisioned machine. The installer supports Python 3.11–3.14 for core dependencies and 3.11–3.13 for Kokoro. Linux 3.12 was exercised. Windows setup is experimental.

## Choose a workflow

Run each example independently from the project root. Replace JOB with a logged identifier.

```bash
python run.py --dry-run --count 3
python run.py --idea "Table for Yesterday" --voice kokoro
python run.py --script episode.json --voice kokoro
python run.py --generate --count 3 --voice kokoro
python run.py --generate --preview
python run.py --generate --mode high-quality --landscape
python run.py --benchmark --device cpu
python run.py --inspect JOB
python run.py --backup
python run.py --resume
python run.py --repair JOB
```

Generation reserves stories in the local database, including previews. Use a separate checkout for disposable trials. Dry runs plan against an empty history and do not reserve a job. A benchmark uses the first script in a temporary directory. See [performance](BENCHMARKS.md) for the comparison method.

| Mode | Portrait dimensions | fps | x264 preset | CRF |
|---|---|---:|---|---:|
| preview | 360 × 640 | 15 | ultrafast | 21 |
| fast | 720 × 1280 | 30 | superfast | 19 |
| balanced | 1080 × 1920 | 30 | veryfast | 17 |
| high-quality | 1080 × 1920 | 30 | fast | 15 |
| ultra | 1080 × 1920 | 60 | medium | 14 |

## Ongoing production

```bash
python run.py --automation --count 3 --voice kokoro
```

The worker resumes pending jobs, checks the local day limit before starting new ones and waits between batches. Defaults are three new jobs per day, Asia/Kolkata, one hour between batches. Manual jobs count toward the automation limit but can be started explicitly beyond it. Stop with Ctrl+C. The worker exits when it exhausts the eight examples.

For fresh scripts, install and run a licensed JSON-capable instruction model in Ollama on loopback port 11434. Set `model` in an ignored local.json to its installed tag, then use `python run.py --config local.json --automation --count 3 --voice kokoro`. Try `--dry-run` first. Model quality varies. To supply your own material, save one [story object](examples/stories.json) as episode.json. The [writing brief](config/prompt.txt) gives constraints.

## Review and operation

Only a technically passing draft becomes a master. Read quality.json, watch the entire movie and check rights and title. The weighted score starts empty. Scheduling requires a matching review, at least 90 points, explicit channel configuration and approval. **Generation never uploads.**

* [Setup, recovery, host integrations, service and publishing](docs/guide.md)
* [Architecture and audit](ARCHITECTURE.md) · [Known issues](KNOWN_ISSUES.md) · [Change log](CHANGELOG.md)
* [Plan](IMPLEMENTATION_PLAN.md) · [Progress](PROGRESS.md) · [Tests](tests/) · [Role instructions](skills/)
* [Historical examples](examples/) contain earlier reports and stills. Their proxy scores predate this review system.

MIT project license. External programs, speech data, model weights and fonts have separate terms. Unaffiliated with Roblox.
