# Blockstage upgrade status

A tested CPU production path is available for review. Keep unattended publication disabled. The performance targets remain unmet and hardware, operating system and external-service validation is incomplete.

- [Repository findings](REPOSITORY_AUDIT.md)
- [Implementation and scoring](OPTIMIZATION_REPORT.md)
- [Measurements](BENCHMARKS.md)
- [Security review](SECURITY_AUDIT.md)
- [Test evidence](TEST_REPORT.md)
- [Installation, operations and recovery](guide.md)

## Migration

Stop the worker with Ctrl+C. Back up output including studio.sqlite. Update the checkout and run bash install.sh or .\\install.ps1. Run python run.py --doctor and python -m unittest discover -s tests -v. No database migration is required. Existing ready masters stay in place. The first resume of a legacy pending job rebuilds missing checkpoints. Reuse the original config and device. A model must accept structured JSON output. Use the default disabled publishing setting during validation.

## Remaining engineering work

Measure repeated renders on each target device. Add true phoneme and word alignment, foot locking, collision handling and deeper motion variation. Review licensed local neural voices with native listeners. The three bundled scripts remain finite. Model-assisted variety and semantic originality require evaluation. Validate quota handling and ambiguous upload recovery in a controlled channel. Exercise shutdown, restart and disk behavior through extended soak tests. Enforce required CI checks in repository settings before release.
