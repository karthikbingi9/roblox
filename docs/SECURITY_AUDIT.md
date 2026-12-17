# Security review

A pattern scan of tracked snapshot files found no matches for common Google, GitHub, AWS access key or private key headers. This does not cover all secret formats or prior revisions. pip-audit reported no known vulnerabilities for requirements.txt and requirements-youtube.txt in the local resolution. Native libraries, installed drivers and model files require separate maintenance.

Keep STUDIO_CLIENT and STUDIO_OAUTH outside the repository. The OAuth reader now rejects in-tree token paths and POSIX group or world permission bits. Use chmod 600 on the token and a private directory. Windows users must manage ACLs. Restrict access to output and the SQLite ledger. Checkpoint hashes detect accidental corruption, not hostile local rewrites.

Subprocess arguments are lists. Speech uses text files. Model replies are bounded to 256 KiB before parsing and checked against local cast and script rules. Trust only an operator-controlled loopback service, proxy settings and local configuration. Do not run untrusted projects with publishing credentials. No network sandbox is provided.

The uploader requires explicit consent, channel identity, disclosures, the reviewed video hash and a new reservation. The hash covers only the movie. Recheck metadata and timing separately. On uncertain API outcomes keep the reservation and reconcile in Studio. Quota accounting, automatic recovery of ambiguous uploads and automatic publishing remain outside this change.
