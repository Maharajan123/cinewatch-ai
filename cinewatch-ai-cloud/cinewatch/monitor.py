import argparse
from .config import load_rules, feed_urls
from .sources import fetch_feed, is_available
from .matcher import matches, alert_key
from .store import already_alerted, record_alert
from .notify import notify

def run(dry_run=False):
    rules, urls = load_rules(), feed_urls()
    if not urls:
        print("No authorized JSON feed configured. No live booking check was performed.")
        return 0
    events=[]
    for platform,url in urls.items():
        try:
            batch=fetch_feed(platform,url); print(f"{platform}: {len(batch)} events"); events.extend(batch)
        except Exception as exc: print(f"{platform} feed error: {exc}")
    found=0
    for rule in rules:
        for event in events:
            if not is_available(event) or not matches(rule,event): continue
            key=alert_key(rule,event)
            if dry_run: print("[DRY RUN] match:",key); found+=1; continue
            if already_alerted(key): print("Duplicate suppressed:",key); continue
            print("Availability match:",key)
            email_ok,push_count=notify(rule,event)
            record_alert(key,rule,event)
            print(f"Alert sent. email={email_ok}, push_devices={push_count}")
            found+=1
    print(f"Finished: {found} matches, {len(rules)} rules, {len(events)} feed events.")
    return found

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--dry-run",action="store_true")
    run(parser.parse_args().dry_run)
