from fastapi import FastAPI, Request, Depends
from starlette.middleware.sessions import SessionMiddleware
from authlib.integrations.starlette_client import OAuth
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
import os
from dotenv import load_dotenv
load_dotenv()

from database import engine, Base
from models import User, Reminder
from dependencies import get_db
from auth import get_current_user
from jwt_utils import create_access_token
from ai_utils import parse_reminder_with_ai
from scheduler import start_scheduler

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY")
)

oauth = OAuth()
oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

@app.on_event("startup")
def startup():
    start_scheduler()

@app.get("/")
def root():
    return {"message": "SmartHealth Backend is Running"}

@app.get("/login/google")
async def login_google(request: Request):
    return await oauth.google.authorize_redirect(
        request, "http://127.0.0.1:8000/auth/google/callback"
    )

@app.get("/auth/google/callback")
async def auth_google_callback(request: Request, db: Session = Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)
    info = token["userinfo"]

    user = db.query(User).filter(User.email == info["email"]).first()
    if not user:
        user = User(email=info["email"], name=info["name"])
        db.add(user)
        db.commit()
        db.refresh(user)

    jwt_token = create_access_token({"user_id": user.id, "email": user.email})

    return RedirectResponse(
        url=f"/frontend/index.html?token={jwt_token}"
    )

@app.post("/reminders/ai")
def create_reminder_ai(
    text: str,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    data = parse_reminder_with_ai(text)

    reminder = Reminder(
        title=data["title"],
        remind_at=datetime.fromisoformat(data["remind_at"]),
        user_id=user_id
    )
    db.add(reminder)
    db.commit()

    return {"message": "Reminder created"}
