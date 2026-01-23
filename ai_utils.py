from datetime import datetime, timedelta

def parse_reminder_with_ai(text: str):
    return {
        "title": text.replace("remind me to", "").strip(),
        "remind_at": (datetime.utcnow() + timedelta(minutes=2)).isoformat()
    }
