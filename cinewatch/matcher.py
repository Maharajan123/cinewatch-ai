from datetime import datetime

def norm(value):
    return " ".join(str(value or "").casefold().split())

def matches(rule, event):
    if norm(rule.get("movie")) not in norm(event.get("movie")): return False
    if norm(rule.get("city")) != norm(event.get("city")): return False
    if str(rule.get("date", "")) != str(event.get("date", "")): return False
    platforms = [norm(x) for x in rule.get("platforms", [])]
    if platforms and norm(event.get("platform")) not in platforms: return False
    try:
        t = datetime.strptime(str(event.get("showtime", "")), "%H:%M").time()
        start = datetime.strptime(rule.get("time_from", "00:00"), "%H:%M").time()
        end = datetime.strptime(rule.get("time_to", "23:59"), "%H:%M").time()
    except ValueError:
        return False
    return start <= t <= end if start <= end else (t >= start or t <= end)

def alert_key(rule, event):
    return "|".join(str(x or "") for x in [rule.get("id"),event.get("platform"),event.get("date"),event.get("showtime"),event.get("booking_url")])
