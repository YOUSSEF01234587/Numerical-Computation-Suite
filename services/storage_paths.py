import os
from pathlib import Path

APP_NAME = "Numerical Methods Studio"

if os.name == "nt":
    DATA_ROOT = Path(os.environ.get("APPDATA", Path.home())) / APP_NAME
else:
    DATA_ROOT = Path.home() / ".local" / "share" / APP_NAME

DATA_DIR = DATA_ROOT / "data"
REPORTS_DIR = DATA_ROOT / "reports"

DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

HISTORY_FILE = DATA_DIR / "history.json"
