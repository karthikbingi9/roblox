# Blockstage • roblox

An offline-first studio for animated two-person comedy. Python directs articulated 3D block characters, generates voices and music, and assembles a captioned MP4. The models and stages are procedural. No Roblox account, assets or game client required.

| Principal for Nine Minutes | The Ocean Wants a Refund | My Shadow Has a Job |
|---|---|---|
| ![School](examples/Principal/frame.jpg) | ![Beach](examples/Ocean/frame.jpg) | ![Fantasy](examples/Shadow/frame.jpg) |
| 33.23 s • [report](examples/Principal/quality.json) | 31.83 s • [report](examples/Ocean/quality.json) | 31.13 s • [report](examples/Shadow/quality.json) |

These are frames from actual CPU renders. Each example folder has the shot list, captions, metadata and QA summary. Regenerate the movies locally with the commands below. Encoded bytes can vary across systems.

## First run on Ubuntu 24.04

Use Python 3.11–3.14. The installer uses apt and creates a virtual environment. Run from the checkout root.

```bash
git clone https://github.com/karthikbingi9/roblox.git
cd roblox
bash install.sh
source .venv/bin/activate
python run.py --dry-run
python run.py --generate --count 3
```

Open `output/<job>/final.mp4`. A successful run prints the path. The default is 1080 × 1920 at 30 fps, H.264/AAC. Use `--landscape` for 1920 × 1080. Pick `--preview` for a smaller 360 × 640 test. History includes previews, so use a separate checkout for disposable trials.

## Make a new story

The base install includes three original scripts. It stops when they are exhausted. For custom work, save one object like those in [stories.json](examples/stories.json) as episode.json and run `python run.py --script episode.json`. An agent can write this file using [the brief](config/prompt.txt).

For ongoing idea generation, run Ollama locally with an installed, licensed instruction model. Create local.json containing `{"model":"YOUR_INSTALLED_MODEL_TAG"}` and use its exact tag. The model must support JSON output. No hosted model key is needed.

```bash
python run.py --config local.json --idea "A student accidentally becomes the principal"
python run.py --config local.json --batch --count 10
python run.py --config local.json --automation
```

## Scope

This is a working prototype. The two actors share a fixed stage, gesture library and edit grammar. Expect synthetic speech, some clipping and occasional foot sliding. Mouth motion follows energy. Captions use estimated phrase timing. Review every master before release. The 85-point threshold is a technical screening rule. It cannot establish originality or entertainment value. Uploads require separate setup and approval.

See the [operator guide](docs/guide.md), [reference audit](docs/audit.md), [skills](skills/) and [tests](tests/test_studio.py). MIT licensed. Unaffiliated with Roblox.

## Recovery and resource controls

Start with [the upgrade report](docs/FINAL_REPORT.md) and [measurements](docs/BENCHMARKS.md).
Run `python run.py --generate --profile low` for a single speech worker and one x264 thread.
Balanced uses four x264 threads. Performance permits up to eight. Quality uses x264 medium at CRF 15.
Preview uses 360 × 640 at 15 fps. All other profiles retain the configured dimensions and frame rate.
Use `--device cpu` on Linux for Mesa software rendering. GPU mode still uses CPU encoding.

Check [the operator guide](docs/guide.md) before restarting automation or enabling uploads.

## Antigravity daily generation

Open this checkout in Antigravity App. Run `py -3.12 antigravity_setup.py` on Windows or `python3 antigravity_setup.py` on Linux. The setup uses the existing virtual environment or runs the platform installer. It checks the media tools, installs local skills and prints an /automation request. Paste it into the project conversation, run the permissions test, review the grants and enable the automation. The test may produce one extra episode. Use the same local checkout, keep the host awake and disable other schedulers. Pause in Automations to stop.

The requested cron is `CRON_TZ=Asia/Kolkata 0 2,5,7 * * *`. Antigravity writes one original script per trigger. It uses the agent account and may consume its quota. Local rendering requires no Ollama model in this mode. Generation never authorizes publishing. The separate YouTube slot defaults remain unchanged.
