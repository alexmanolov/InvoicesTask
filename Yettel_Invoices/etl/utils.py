import os, sys
from datetime import datetime

def ensure_dir(p: str):
    """Create directory if it does not exist."""
    os.makedirs(p, exist_ok=True)

def log(msg: str):
    """Simple logger with timestamp."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")
    sys.stdout.flush()

def safe_get(d: dict, keys, default=None):
    """Return first available non-empty value from dictionary by list of keys."""
    for k in keys if isinstance(keys, (list, tuple)) else [keys]:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default

def to_decimal(x):
    """Convert to float rounded to 2 decimals, return 0 on error or empty."""
    try:
        if x in (None, ""):
            return 0
        return round(float(x), 2)
    except Exception:
        return 0
