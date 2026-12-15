"""
Starts the Flask WhatsApp webhook on port 5001 in a background daemon thread.
Imported once at Streamlit startup so both services share the same process on Render.
"""
from __future__ import annotations

import threading
import os
import logging

_started = False


def start_webhook_thread(port: int = 5001) -> None:
    """Launch Flask webhook in a background thread (idempotent)."""
    global _started
    if _started:
        return
    _started = True

    def _run() -> None:
        try:
            from dotenv import load_dotenv
            from flask import Flask, jsonify, request
            from whatsapp_integration import (
                ENV_PATH,
                init_whatsapp_db,
                process_incoming_whatsapp_text,
            )

            load_dotenv(ENV_PATH)
            init_whatsapp_db()

            flask_app = Flask(__name__)
            log = logging.getLogger("werkzeug")
            log.setLevel(logging.ERROR)   # silence Flask request logs in Streamlit output

            @flask_app.route("/health", methods=["GET"])
            def health():
                return jsonify({"status": "ok", "service": "whatsapp_webhook"}), 200

            @flask_app.route("/webhook", methods=["GET"])
            def verify():
                verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "").strip()
                mode      = request.args.get("hub.mode")
                token     = request.args.get("hub.verify_token")
                challenge = request.args.get("hub.challenge")
                if mode == "subscribe" and verify_token and token == verify_token:
                    print("[Webhook] Meta verification successful")
                    return challenge or "", 200
                return "Verification failed", 403

            @flask_app.route("/webhook", methods=["POST"])
            def receive():
                data = request.get_json(silent=True) or {}
                try:
                    for entry in data.get("entry", []):
                        for change in entry.get("changes", []):
                            for message in change.get("value", {}).get("messages", []):
                                if message.get("type") != "text":
                                    continue
                                sender       = message.get("from", "")
                                message_text = message.get("text", {}).get("body", "")
                                message_id   = message.get("id", "")
                                if not message_text.strip():
                                    continue
                                outcome = process_incoming_whatsapp_text(
                                    sender=sender,
                                    message_text=message_text,
                                    source="WhatsApp Webhook",
                                    message_id=message_id,
                                )
                                if not outcome.get("duplicate"):
                                    a = outcome["analysis"]
                                    print(f"[Webhook] {sender} → {a['prediction']} ({a['scam_probability']:.1f}%)")
                except Exception as exc:
                    print(f"[Webhook] Error: {exc}")
                return "EVENT_RECEIVED", 200

            print(f"[Webhook] Starting Flask on port {port}")
            flask_app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)

        except Exception as exc:
            print(f"[Webhook] Failed to start: {exc}")

    t = threading.Thread(target=_run, daemon=True)
    t.start()
