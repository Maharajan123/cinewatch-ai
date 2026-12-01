import requests
AVAILABLE = {"available", "bookings_open", "open", "on_sale", "live"}

def fetch_feed(platform, url, timeout=15):
    # Fetch a permitted JSON feed only; no HTML scraping or access-control bypass.
    response = requests.get(url, timeout=timeout, headers={"Accept":"application/json","User-Agent":"CineWatchAI/1.0"})
    response.raise_for_status()
    payload = response.json()
    events = payload if isinstance(payload, list) else payload.get("events", []) if isinstance(payload, dict) else None
    if not isinstance(events, list):
        raise ValueError(f"{platform}: expected JSON array or object containing events[]")
    result = []
    for event in events:
        if isinstance(event, dict):
            item = dict(event)
            item["platform"] = platform
            item["status"] = str(item.get("status", "")).strip().lower()
            result.append(item)
    return result

def is_available(event):
    return str(event.get("status", "")).strip().lower() in AVAILABLE
