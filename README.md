# WhatsApp booking demo (terminal + dashboard prototype)

## What this is
A stripped-down proof of the WhatsApp booking agent + owner dashboard,
sharing one SQLite database (`clinic.db`). No internet/API keys needed —
the agent uses simple keyword matching as a stand-in for the real LLM call.

## Run the booking agent (terminal)
```
python3 booking_agent.py
```
Try typing: `are you open for a checkup?` then a time like `10:30`.

## Run the dashboard
```
pip install streamlit pandas
streamlit run dashboard.py
```
Opens in your browser. Refresh after making a booking in the terminal
to see it appear.

## What's stubbed vs. real
- **Real**: booking logic, database schema, dashboard metrics/table —
  this is the actual shape of the production system.
- **Stubbed**: `classify_intent()` in booking_agent.py uses keyword
  matching instead of an LLM call, and there's no WhatsApp connection —
  just a terminal chat loop standing in for incoming/outgoing messages.

## Next steps toward the real version
1. Swap `classify_intent()` for a Gemini/Ollama call
2. Connect to WhatsApp Business Cloud API (webhook receives real messages)
3. Add the reminder scheduler (cron job querying upcoming slot_time)
4. Add M-Pesa STK push for deposit-to-confirm bookings
