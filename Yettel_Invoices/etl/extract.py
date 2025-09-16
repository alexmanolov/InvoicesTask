import requests, os
from .utils import ensure_dir, log

def fetch_and_land(cfg):
    """
    Extract step:
    - Download JSON from the given source URL
    - Save it to the bronze layer (landing zone)
    """
    bronze_dir = os.path.dirname(cfg.bronze_path)
    ensure_dir(bronze_dir)

    log(f"Downloading JSON from {cfg.source_url} …")
    r = requests.get(cfg.source_url, timeout=30)
    r.raise_for_status()

    with open(cfg.bronze_path, "wb") as f:
        f.write(r.content)

    log(f"Saved raw JSON to {cfg.bronze_path}")
    return cfg.bronze_path
