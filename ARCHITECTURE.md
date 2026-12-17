# Architecture and audit

The baseline was main at 14031a0. The audit covered the 72 tracked files, five commits, existing instructions, three sample packs and test workflow. Those packs contained stills and reports. A fresh baseline render supplied the comparison MP4. [Historical reference notes](docs/audit.md) describe an earlier project phase.

| Priority | Baseline observation | Effort | Production impact and response |
|---|---|---|---|
| High | A technical proxy could exceed the score threshold without perceptual review | Medium | Separate technical acceptance, weighted review, asset approval and upload consent |
| High | One draft and board acted as a cache without shot integrity checks | High | Hash each beat and source revision, rebuild damaged clips and remux |
| High | Flite with one envelope per line and approximate captions | High | Optional local duration-aware speech, shaped mouths, highlighted words and subtitle sidecars |
| High | No persistent attempt budget or exclusive long-running worker | Medium | SQLite attempts, operator recovery, per-host locks and daily admission limits |
| Medium | Three examples, literal repetition checks and limited direction | Medium | Five more scripts, phrase overlap, candidate ranking, reaction shots and prop cues |
| Medium | Generic credentials and scheduling errors, limited tests | Medium | Offline plan, reservation checks, protected metadata, explicit daily limits and CI on CPU |
| Open | Similar sets, simple gestures, weak semantic checks and no authenticated retention data | High | Editorial review required. Track in [known issues](KNOWN_ISSUES.md) |

## Data path

1. run.py validates defaults, overrides and command-line flags. studio/queue.py checks SQLite integrity and refuses an unknown newer version. Production history includes pending and rejected episodes. A local file lock serializes job writes and inspection. A separate scheduler lock remains held while waiting.
2. studio/story.py accepts the exact typed script fields title, cast, place and lines. Two actors alternate for 10–16 lines and 65–125 words. Check title, hook, last line, full text and three-word overlap against history. This is lexical screening. Only creative candidate generation uses Ollama. Existing scripts, editing, validation and scheduling use local code.
3. studio/voice.py uses registered identities and generates takes concurrently. The model session lives in the worker process. Tokenization uses a lock. Voice-cache files contain numeric PCM, JSON timing and a checksum, loaded without pickle. A profile, text, mood or model change changes the key. studio/audio.py derives word cues, 50 Hz jaw and width/opening trajectories, pauses, ducked tones, mono mix, ASS and SRT. Flite supplies energy only.
4. studio/production.py writes the version 2 board. Each line owns its actor, start, stop, end, pose, expression, shot, speech timing, visemes and optional prop state. Times use seconds, word and phone offsets are relative to speech onset. The render subprocess runs in its own POSIX session with a timeout.
5. studio/scene.py places two hierarchical actors in a procedural set. studio/gl.py caches rounded meshes per context. studio/render.py partitions the time line at the ceiling of the next frame boundary, checks clip digests and sends changed intervals to a process pool. A worker streams RGB to FFmpeg with global caption time and local video timestamps. Concatenation copies H.264 and encodes normalized AAC. No per-frame image directory is needed.
6. studio/quality.py decodes the master, verifies sidecars, timing and energy and writes quality.json. Only a pass promotes the draft. Review records bind the video and metadata hashes. studio/youtube.py rechecks eligibility and verifies the channel before reserving a unique hash, job and time. Batch generation cannot invoke this path.
7. The status command reads the last 50 records. Per-job metrics, JSON events and optional owned-channel statistics support review. Only bounded numeric statistics with validated titles reach the creative prompt. There is no automatic change to security, publishing permissions or runtime code.

## Recovery boundary

The single-host SQLite ledger holds jobs, production settings and attempts, the next batch time and upload reservations. Additional tables preserve the baseline jobs and uploads. Planning precedes reservation. Pending work survives a worker restart. Exhausted attempts quarantine the job. A repair keeps the prior master and sidecars when present, then reproduces the script using current source. Hash checks detect accidental corruption. Local disk and the operator remain trusted. Neither SQLite nor filesystem hashes attest authorship or confer asset rights.

See the [operator guide](docs/guide.md) for backups, rollout, migration and rollback.
