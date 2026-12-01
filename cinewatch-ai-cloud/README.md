# CineWatch AI — cloud-first, ₹0 deployment

A configurable movie-booking availability monitor designed to run on GitHub Actions while your laptop and phone are off.

## Included
- Scheduled GitHub Actions workflow (default 00:01–01:00 Asia/Kolkata, every 5 minutes).
- Movie/city/date/platform/showtime rules in `config/movies.json`.
- Authorized JSON feed adapters for BookMyShow, District or another permitted provider.
- Firebase Firestore for duplicate-alert history and FCM device tokens.
- Gmail SMTP notifications and Firebase Cloud Messaging push notifications.
- Android PWA dashboard and manual workflow trigger.

## Important limitations
1. No private BookMyShow or District API is included. Real detection requires an official or otherwise authorized JSON availability feed. Do not bypass login, CAPTCHA, rate limits or anti-bot controls.
2. GitHub scheduled workflows can be delayed during high load; exact-minute execution is not guaranteed.
3. FCM delivery, sound and vibration depend on Android/browser permissions, battery settings and Do Not Disturb. A PWA cannot force a ringtone or wake a switched-off phone.
4. GitHub Pages hosts the static dashboard; GitHub Actions runs the scheduled monitor.
5. Keep Firebase on Spark. Never enable Blaze, attach billing, or start a paid trial. If a quota is reached, stop rather than upgrade.

## Architecture
`GitHub Actions → Python monitor → authorized JSON feed → Firestore → Gmail + FCM → Android PWA`

## Firebase setup (Spark only)
1. Create `CineWatch-AI` at https://console.firebase.google.com/.
2. Stay on Spark. Do not add billing details or switch to Blaze.
3. Create Firestore Database (production mode).
4. Authentication → Sign-in method → enable Anonymous.
5. Project settings → General → add a Web app. Copy its config into `docs/firebase-config.js`.
6. Project settings → Cloud Messaging → create Web Push certificate keys. Put the public VAPID key in `docs/firebase-config.js`.
7. Project settings → Service accounts → generate a service account key if available without billing. Store the JSON only in GitHub Actions secret `FIREBASE_SERVICE_ACCOUNT_JSON`.
8. Publish `firestore.rules` from Firestore → Rules.

## Gmail setup
1. Enable Google 2-Step Verification.
2. Create a Gmail App Password if your account supports it.
3. Add it as GitHub secret `GMAIL_APP_PASSWORD`. Never use your normal Gmail password.
4. Set `GMAIL_ADDRESS` and `ALERT_EMAIL_TO` as secrets.

## GitHub setup
1. Create a public repository named `cinewatch-ai` if you want standard hosted runners without private-repository minutes. Public means the source code is visible; keep all credentials in Actions Secrets.
2. Upload the project contents to the repository root.
3. Settings → Secrets and variables → Actions → add:
   - `FIREBASE_PROJECT_ID`
   - `FIREBASE_SERVICE_ACCOUNT_JSON` (one-line JSON)
   - `GMAIL_ADDRESS`
   - `GMAIL_APP_PASSWORD`
   - `ALERT_EMAIL_TO`
   - `BOOKMYSHOW_FEED_URL` (optional authorized feed)
   - `DISTRICT_FEED_URL` (optional authorized feed)
4. Enable Actions and run `CineWatch Monitor` manually once.

## Publish Android PWA
1. Edit `docs/firebase-config.js` with your Firebase web config and public VAPID key.
2. In GitHub Settings → Pages, deploy from branch `main`, folder `/docs`.
3. Open the HTTPS Pages URL in Chrome on Android.
4. Tap Enable notifications and allow permission.
5. Chrome menu → Add to Home screen / Install app.

## Configure movie rules
Edit `config/movies.json` and commit:
```json
[
  {
    "id": "avengers-doomsday-bangalore",
    "movie": "Avengers: Doomsday",
    "city": "Bengaluru",
    "platforms": ["BookMyShow", "District"],
    "date": "2026-12-18",
    "time_from": "00:01",
    "time_to": "01:00",
    "enabled": true
  }
]
```
Change the date to the actual target. Add more objects for other movies/cities/showtime windows.

## Authorized feed schema
A configured feed must return either an array or `{ "events": [...] }`:
```json
{
  "events": [{
    "movie": "Avengers: Doomsday",
    "city": "Bengaluru",
    "date": "2026-12-18",
    "showtime": "00:30",
    "status": "available",
    "booking_url": "https://example.com/booking"
  }]
}
```
Available status values: `available`, `bookings_open`, `open`, `on_sale`, `live`. A normal website URL is not automatically a JSON API.

## Local dry run
Python 3.11 or 3.12 recommended:
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m cinewatch.monitor --dry-run
```

## ₹0 checklist
- Firebase Spark only; never enable Blaze.
- No payment method, paid trial, paid hosting, LLM, Twilio, paid SMS or paid WhatsApp provider.
- Public GitHub repo is required for free standard hosted runners; secrets must never be committed.
- WhatsApp is intentionally omitted because proactive WhatsApp Business messaging may incur charges and require approved business setup.
- If free quotas are exhausted, disable monitoring; do not upgrade.
