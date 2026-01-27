from fastapi import FastAPI, Query, status, Request, HTTPException, BackgroundTasks
import requests
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from .botLLM import ask_ai
# Create all tables
# Base.metadata.create_all(bind=engine)

tokens = load_dotenv()

app = FastAPI()
# API = "https://graph.facebook.com/v13.0/me/messages?access_token="+PAGE_ACCESS_TOKEN

VERIFY_TOKEN = "testAPI"  # same as Meta dashboard
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
GRAPH_API = "https://graph.facebook.com/v24.0/me/messages"


@app.get("/webhook")
def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    return "Verification failed"

@app.post("/webhook")
async def receive_message(request: Request, background_tasks: BackgroundTasks):
    payload = await request.json()

    for entry in payload.get("entry", []):
        for event in entry.get("messaging", []):

            if event.get("message", {}).get("is_echo"):
                continue

            if "message" in event and "text" in event["message"]:
                sender_id = event["sender"]["id"]
                user_text = event["message"]["text"]
                background_tasks.add_task(handle_message, sender_id, user_text)
                # send_message(sender_id, ask_ai(user_text))
    return {"status": "ok"}


def handle_message(sender_id: str, user_text: str):
    reply = ask_ai(user_text)
    send_message(sender_id, reply)

def send_message(recipient_id: str, text: str):
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }

    params = {"access_token": PAGE_ACCESS_TOKEN}

    r = requests.post(GRAPH_API, params=params, json=payload)
    print(r.text)


@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}