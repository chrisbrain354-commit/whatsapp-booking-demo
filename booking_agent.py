"""
WhatsApp booking agent — terminal test version.

This mimics what the real WhatsApp webhook + LLM agent will do:
  1. Read an incoming message
  2. Classify intent (inquiry / booking / confirm slot)
  3. Respond + write to the shared database

In production, step 2 is an LLM call (Gemini/Ollama). Here it's a simple
keyword-based stand-in so you can test the full flow with no internet
and no API key. Swapping in a real LLM later only touches classify_intent().
"""
import time
import random
from datetime import datetime
import db

AVAILABLE_SLOTS = ["10:30am", "12:00pm", "2:00pm"]
SERVICE_DEFAULT = "general checkup"


class Session:
    """Tracks where a single customer is in the booking flow."""
    def __init__(self, phone):
        self.phone = phone
        self.state = "start"      # start -> proposed -> confirmed
        self.name = "Customer"
        self.service = SERVICE_DEFAULT
        self.chosen_slot = None


def _match_slot(text):
    text = text.lower()
    for slot in AVAILABLE_SLOTS:
        time_part = slot.replace("am", "").replace("pm", "")
        if time_part in text or slot in text:
            return slot
    return None


def classify_intent(text):
    text = text.lower()
    if _match_slot(text):
        return "slot_choice"
    if any(w in text for w in ["book", "appointment", "checkup", "open", "available"]):
        return "booking_inquiry"
    if "cancel" in text:
        return "cancel"
    return "unknown"


def handle_message(session: Session, text: str) -> str:
    start = time.time()
    db.log_message(session.phone, "in", text)

    intent = classify_intent(text)

    if intent == "booking_inquiry" and session.state == "start":
        session.state = "proposed"
        reply = (
            f"We're open today. I can book you a {session.service} — "
            f"would {AVAILABLE_SLOTS[0]} or {AVAILABLE_SLOTS[1]} work better?"
        )

    elif intent == "slot_choice" and session.state == "proposed":
        chosen = _match_slot(text) or AVAILABLE_SLOTS[0]
        session.chosen_slot = chosen
        session.state = "confirmed"
        db.add_booking(session.name, session.phone, session.service, chosen)
        reply = (
            f"Booked — {chosen}, {session.service}. "
            f"You'll get a reminder 2 hours before. Reply CANCEL anytime to change it."
        )

    elif intent == "cancel":
        reply = "No problem, I've noted the cancellation request. Anything else I can help with?"

    else:
        reply = "Hi! I can help you check availability or book an appointment — what are you looking for?"

    elapsed = round(time.time() - start, 2)
    db.log_message(session.phone, "out", reply, response_seconds=elapsed)
    return reply


def run_terminal_chat():
    db.init_db()
    print("=== WhatsApp booking agent (terminal test mode) ===")
    print("Type as if you're the customer. Try: 'are you open today?' then pick a time.")
    print("Type 'quit' to exit.\n")

    phone = f"+254700{random.randint(100000,999999)}"
    session = Session(phone)

    while True:
        text = input("You: ").strip()
        if text.lower() in ("quit", "exit"):
            break
        reply = handle_message(session, text)
        print(f"Agent: {reply}\n")


if __name__ == "__main__":
    run_terminal_chat()