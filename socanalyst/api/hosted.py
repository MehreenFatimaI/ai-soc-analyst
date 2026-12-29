"""The app that a hosting provider runs. It refuses to start without a strong key, so it is never open by mistake."""

import os

from socanalyst.api.app import create_app

MIN_KEY_CHARS = 32

key = os.environ.get("ANALYSIS_API_KEY", "").strip()
if len(key) < MIN_KEY_CHARS:
    raise RuntimeError(f"Set ANALYSIS_API_KEY to a random value of at least {MIN_KEY_CHARS} characters.")

app = create_app(api_key=key)
