# Release evaluation • version 2

## Five original masters

The five scripts follow the three legacy stories in examples/stories.json. They were produced through the real speech, board, render and inspection modules in dedicated sample directories with precomputed local speech. The separately tested CLI queue was not used to assign sample IDs. Each MP4 passed all 13 programmed checks. All five remain unapproved. Encodes used 1080 × 1920, 30 fps, H.264 yuv420p, 48 kHz AAC and CPU Kokoro.

| Story | Set and cast | Seconds | Frames | Minimum envelope correlation | Decoded peak |
|---|---|---:|---:|---:|---:|
| Table for Yesterday | Restaurant, Gus and Kit | 30.967 | 929 | 0.988 | 0.844 |
| The Emergency Contact | School, Pip and Vale | 30.967 | 929 | 0.986 | 0.843 |
| The Spare Wish | Fantasy, Lux and Bo | 30.967 | 929 | 0.992 | 0.845 |
| Five More Minutes | Bedroom, Min and Dex | 31.067 | 932 | 0.992 | 0.845 |
| The Lifeguard Test | Beach, Remy and Lin | 31.067 | 932 | 0.982 | 0.851 |

All 4,651 frames and the audio streams were decoded. Speech-to-envelope correlation measures timing of the control signal against the final mix. It cannot prove a visible mouth shape is correct. Kokoro supplied phonemes on 62 lines. Two lines in The Spare Wish used estimated word starts when the token counts diverged. The QA archive contains scripts, time lines, captions, contact sheets and checksums.

## Viewing notes

These observations come from sampled frames and playback excerpts, including spoken endings. This was not a human screening or a frame-by-frame perceptual inspection.

* **Table for Yesterday** • The missing tip pays off in the soup line. The pause after the single-word question helps the reveal. Red and orange silhouettes stay distinct, though the awning competes with the hat. The repeated close-ups carry most of the action.
* **The Emergency Contact** • The stern British delivery contrasts well with Pip's matter-of-fact defense. The tennis ball gives the last line a second meaning. The teacher dominates several close views. The dog and window incident remain offscreen. The final consonant sounds slightly synthetic.
* **The Spare Wish** • The time calculation makes the snooze callback work. Glasses and purple towers make the pair easy to identify. The last word has an audible synthetic tail. Check highlighted contractions and the rapid shift to the alarm.
* **Five More Minutes** • The accidental cookie confession is the strongest turn. Min's clipped response and Dex's pause separate the setup and reaction. The room reads like the school set from some angles. A bedside prop or cutaway could improve it.
* **The Lifeguard Test** • An earlier cut hid the flippers and slurred one description. The revised audio clearly says “Small, bright blue, and it wiggled.” A new insert at about 24.85 s shows both fins with a legible caption. The costumes still share similar blues. The two voices are distinct.

Across the five clips the sampled captions have good contrast and leave face space. The cast remains recognizable, upper-body motion repeats, listeners sometimes sit at the frame edge, and high-pitched effect cues recur. Speech is intelligible in the excerpts, with limited emotional range. Motion checks do not certify foot contact, smoothness, silhouette separation, readability on every device or synchronization of every consonant.

## Gates and editorial review

Format, duration, timeline, light, motion, voice, mouth, captions, cast, hook, script, assets and rig must all pass. The program verifies asset file hashes, not legal permissions. History checks run on job admission. The review template also requires a separate asset decision. Inspect the actual master for clipping, missing props, semantics and unauthorized content. Hard failures cannot be waived by a score.

The human rubric allocates 20 each to story and voice, 15 each to visual quality and animation, 10 to lip sync and 5 each to audio, subtitles, camera and originality. There is no human score for any delivered master. No release eligibility or 90-point claim follows from technical success.

## Verification

* Baseline suite 10 passed. Updated Linux suite 26 passed, zero failed, zero skipped in the final local run. Earlier failures in configuration precedence and the skill example assertion were corrected and rerun. The intentional corrupt-container fixture emits an FFmpeg diagnostic.
* One corrupted preview clip triggered one shot rebuild, 11 clip hits and 12 speech hits, yielding the same final hash. Removing caption content failed inspection. Simulated failures exhausted three attempts and quarantined the job.
* Tested a fresh Python environment with existing OS libraries and verified local weights, Kokoro doctor, three queued neural previews, real offline publication planning, repair, backup, benchmark, worker SIGTERM and restart at the daily cap. No network publication or channel lookup was attempted.
* Ruff format, lint, compileall and pip check passed. pip-audit reported no known vulnerabilities in the resolved core, voice and YouTube requirement sets. This does not cover OS codecs, future advisories or the full runtime attack surface.
* Four host installation commands ran locally. Twenty-eight instruction files were checked. Live assistant execution, GPU, Windows, systemd deployment, Ollama writing and real YouTube access remain unverified.
