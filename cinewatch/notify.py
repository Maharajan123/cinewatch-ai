import smtplib
from email.message import EmailMessage
from .config import env
from .store import send_push

def send_email(subject, body):
    sender, password, recipient = env("GMAIL_ADDRESS"), env("GMAIL_APP_PASSWORD"), env("ALERT_EMAIL_TO")
    if not all([sender,password,recipient]):
        print("Email skipped: Gmail secrets are incomplete."); return False
    msg=EmailMessage(); msg["Subject"]=subject; msg["From"]=sender; msg["To"]=recipient; msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com",465,timeout=20) as smtp:
        smtp.login(sender,password); smtp.send_message(msg)
    return True

def notify(rule,event):
    title=f"Bookings may be open: {event.get('movie',rule.get('movie'))}"
    body=(f"Platform: {event.get('platform')}\nCity: {event.get('city')}\nDate: {event.get('date')}\n"
          f"Showtime: {event.get('showtime')}\nBooking: {event.get('booking_url') or 'Open platform app'}\n"
          "Please verify availability on the official platform.")
    email_ok=send_email(title,body)
    push_count=send_push(title,body,event.get("booking_url",""))
    return email_ok,push_count
