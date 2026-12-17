"""One-time OAuth setup, separate from rendering."""

import os
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

target = Path(os.environ["STUDIO_OAUTH"]).expanduser().resolve()
if target.is_relative_to(Path(__file__).resolve().parent):
    raise ValueError("keep credentials outside checkout")
flow = InstalledAppFlow.from_client_secrets_file(
    os.environ["STUDIO_CLIENT"],
    [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.readonly",
    ],
)
credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
with os.fdopen(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
    f.write(credentials.to_json())
