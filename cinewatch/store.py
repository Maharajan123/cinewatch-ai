import hashlib, json
from datetime import datetime, timezone
import firebase_admin
from firebase_admin import credentials, firestore, messaging
from .config import env

_db = None
def db():
    global _db
    if _db is not None: return _db
    project, raw = env("FIREBASE_PROJECT_ID"), env("FIREBASE_SERVICE_ACCOUNT_JSON")
    if not project or not raw: raise RuntimeError("Firebase credentials missing; configure FIREBASE_PROJECT_ID and FIREBASE_SERVICE_ACCOUNT_JSON.")
    try: service = json.loads(raw)
    except json.JSONDecodeError as e: raise RuntimeError("Firebase service account secret must be valid JSON.") from e
    try: firebase_admin.get_app()
    except ValueError: firebase_admin.initialize_app(credentials.Certificate(service), {"projectId":project})
    _db = firestore.client()
    return _db

def _id(key): return hashlib.sha256(key.encode()).hexdigest()
def already_alerted(key): return db().collection("sentAlerts").document(_id(key)).get().exists
def record_alert(key, rule, event):
    db().collection("sentAlerts").document(_id(key)).set({
        "key":key,"ruleId":rule.get("id"),"movie":event.get("movie"),"city":event.get("city"),
        "date":event.get("date"),"showtime":event.get("showtime"),"platform":event.get("platform"),
        "bookingUrl":event.get("booking_url",""),"createdAt":datetime.now(timezone.utc)
    })
def send_push(title, body, url=""):
    sent = 0
    for snap in db().collection("pushTokens").stream():
        token = (snap.to_dict() or {}).get("token")
        if not token: continue
        try:
            messaging.send(messaging.Message(
                token=token, notification=messaging.Notification(title=title, body=body),
                data={"url":url or ""},
                webpush=messaging.WebpushConfig(
                    notification=messaging.WebpushNotification(title=title, body=body, icon="/icon-192.png"),
                    fcm_options=messaging.WebpushFCMOptions(link=url or "")
                )))
            sent += 1
        except Exception as exc: print(f"Push send failed: {exc}")
    return sent
