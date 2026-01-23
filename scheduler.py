from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from database import SessionLocal
from models import Reminder, User
from email_utils import send_email
import asyncio

def check_reminders():
    db = SessionLocal()
    now = datetime.utcnow()

    reminders = db.query(Reminder).filter(
        Reminder.remind_at <= now,
        Reminder.email_sent == False
    ).all()

    for r in reminders:
        user = db.query(User).filter(User.id == r.user_id).first()
        asyncio.run(send_email(
            user.email,
            "SmartHealth Reminder",
            f"⏰ Reminder: {r.title}"
        ))
        r.email_sent = True
        r.sent_at = now
        db.commit()

    db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_reminders, "interval", minutes=1)
    scheduler.start()
