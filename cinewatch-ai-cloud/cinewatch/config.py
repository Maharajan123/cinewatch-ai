import json, os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def env(name, default=""):
    return os.getenv(name, default).strip()

def load_rules():
    with (ROOT / "config" / "movies.json").open(encoding="utf-8") as f:
        rules = json.load(f)
    if not isinstance(rules, list):
        raise ValueError("movies.json must contain a JSON array")
    return [r for r in rules if r.get("enabled", True)]

def feed_urls():
    return {name: env(key) for name, key in [
        ("BookMyShow", "BOOKMYSHOW_FEED_URL"), ("District", "DISTRICT_FEED_URL")
    ] if env(key)}
