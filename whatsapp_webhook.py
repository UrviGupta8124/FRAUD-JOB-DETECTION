"""Meta WhatsApp Cloud API Flask webhook server for FraudGuard Pro (dashboard-only logging)."""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, request

from whatsapp_integration import (
    ENV_PATH,
    init_whatsapp_db,
    process_incoming_whatsapp_text,
)

load_dotenv(ENV_PATH)

app = Flask(__name__)
init_whatsapp_db()


@app.route("/health", methods=["GET"])
def health_check():
    """Local health check for dashboard status."""
    return jsonify({"status": "ok", "service": "whatsapp_webhook"}), 200


@app.route("/detections", methods=["GET"])
def get_detections():
    """Return recent detections as JSON for the Streamlit dashboard."""
    from whatsapp_integration import get_whatsapp_detections, get_whatsapp_stats
    limit = int(request.args.get("limit", 100))
    verdict = request.args.get("verdict", "ALL")
    rows = get_whatsapp_detections(limit=limit, verdict_filter=verdict)
    stats = get_whatsapp_stats()
    return jsonify({"detections": rows, "stats": stats}), 200


@app.route("/webhook", methods=["GET"])
def verify_webhook():
    """Meta WhatsApp webhook verification endpoint."""
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "").strip()
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and verify_token and token == verify_token:
        print("WhatsApp webhook verified!")
        return challenge or "", 200

    return "Verification failed", 403


@app.route("/webhook", methods=["POST"])
def receive_message():
    """Receive incoming Meta WhatsApp webhook events, classify fraud, and log to dashboard DB."""
    data = request.get_json(silent=True) or {}

    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])

                for message in messages:
                    if message.get("type") != "text":
                        continue

                    message_id = message.get("id", "")
                    sender = message.get("from", "")
                    message_text = message.get("text", {}).get("body", "")
                    if not message_text.strip():
                        continue

                    outcome = process_incoming_whatsapp_text(
                        sender=sender,
                        message_text=message_text,
                        source="WhatsApp Webhook",
                        message_id=message_id,
                    )
                    if outcome.get("duplicate"):
                        print(f"[WhatsApp] Duplicate webhook delivery ignored for message_id={message_id}")
                        continue

                    analysis = outcome["analysis"]
                    print(
                        f"[WhatsApp] sender={sender} prediction={analysis['prediction']} "
                        f"scam_prob={analysis['scam_probability']:.2f}% (logged to dashboard)"
                    )
    except Exception as exc:
        print(f"Webhook processing error: {exc}", file=sys.stderr)

    return "EVENT_RECEIVED", 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", os.getenv("WHATSAPP_WEBHOOK_PORT", "5000")))
    app.run(host="0.0.0.0", port=port, debug=False)
