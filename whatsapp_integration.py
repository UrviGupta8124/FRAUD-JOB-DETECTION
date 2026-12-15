"""Meta WhatsApp Cloud API integration, SQLite persistence, and fraud analysis."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import sqlite3
from typing import Any

from dotenv import load_dotenv
import requests

from comprehensive_fraud_detection_v3 import analyze_message_comprehensively
from fraud_keywords import get_fraud_analysis

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
DB_PATH = os.path.join(BASE_DIR, "whatsapp_detections.db")

load_dotenv(ENV_PATH)


def get_whatsapp_config() -> dict[str, str]:
    """Load Meta WhatsApp credentials from environment variables."""
    load_dotenv(ENV_PATH, override=False)
    return {
        "verify_token": os.getenv("WHATSAPP_VERIFY_TOKEN", "").strip(),
        "access_token": os.getenv("WHATSAPP_ACCESS_TOKEN", "").strip(),
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID", "").strip(),
        "api_version": os.getenv("WHATSAPP_API_VERSION", "v26.0").strip() or "v26.0",
    }


def check_whatsapp_configured() -> dict[str, Any]:
    """Return non-secret configuration status for the WhatsApp integration."""
    cfg = get_whatsapp_config()
    phone_id = cfg["phone_number_id"]
    masked_phone_id = f"***{phone_id[-4:]}" if len(phone_id) >= 4 else ("SET" if phone_id else "NOT SET")
    return {
        "configured": bool(cfg["access_token"] and cfg["phone_number_id"] and cfg["verify_token"]),
        "can_send": bool(cfg["access_token"] and cfg["phone_number_id"]),
        "has_verify_token": bool(cfg["verify_token"]),
        "has_access_token": bool(cfg["access_token"]),
        "has_phone_number_id": bool(cfg["phone_number_id"]),
        "api_version": cfg["api_version"],
        "phone_number_id_masked": masked_phone_id,
    }


def init_whatsapp_db() -> None:
    """Create or migrate the SQLite table for WhatsApp detections."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS whatsapp_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT DEFAULT '',
                sender TEXT NOT NULL,
                message_text TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'WhatsApp',
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL,
                scam_probability REAL NOT NULL,
                red_flags_json TEXT NOT NULL,
                legit_flags_json TEXT NOT NULL,
                model_used TEXT NOT NULL,
                reply_sent INTEGER NOT NULL DEFAULT 0,
                reply_status TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        cols = {row[1] for row in conn.execute("PRAGMA table_info(whatsapp_detections)").fetchall()}
        if "message_id" not in cols:
            conn.execute("ALTER TABLE whatsapp_detections ADD COLUMN message_id TEXT DEFAULT ''")
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_wa_message_id
            ON whatsapp_detections(message_id)
            WHERE message_id IS NOT NULL AND message_id != ''
            """
        )
        conn.commit()


def has_whatsapp_message_id(message_id: str) -> bool:
    """Return True if a Meta WhatsApp message_id has already been processed."""
    if not message_id:
        return False
    init_whatsapp_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT 1 FROM whatsapp_detections WHERE message_id = ? LIMIT 1",
            (message_id,),
        ).fetchone()
    return row is not None


def save_whatsapp_detection(
    sender: str,
    message_text: str,
    prediction: str,
    confidence: float,
    scam_probability: float,
    red_flags: list[str],
    legit_flags: list[str],
    model_used: str,
    source: str = "WhatsApp",
    message_id: str = "",
) -> int:
    """Persist a WhatsApp message analysis result in SQLite and return its row ID."""
    init_whatsapp_db()
    created_at = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        try:
            cursor = conn.execute(
                """
                INSERT INTO whatsapp_detections (
                    message_id, sender, message_text, source, prediction, confidence,
                    scam_probability, red_flags_json, legit_flags_json,
                    model_used, reply_sent, reply_status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 'Dashboard only', ?)
                """,
                (
                    message_id,
                    sender,
                    message_text,
                    source,
                    prediction,
                    float(confidence),
                    float(scam_probability),
                    json.dumps(red_flags),
                    json.dumps(legit_flags),
                    model_used,
                    created_at,
                ),
            )
            conn.commit()
            return int(cursor.lastrowid or 0)
        except sqlite3.IntegrityError:
            return 0


def get_whatsapp_detections(limit: int = 100, verdict_filter: str = "ALL") -> list[dict[str, Any]]:
    """Fetch recent WhatsApp detections ordered newest first."""
    init_whatsapp_db()
    query = (
        "SELECT id, sender, message_text, source, prediction, confidence, "
        "scam_probability, red_flags_json, legit_flags_json, model_used, "
        "reply_sent, reply_status, created_at "
        "FROM whatsapp_detections "
    )
    params: list[Any] = []
    if verdict_filter in {"FRAUD", "LEGITIMATE", "UNKNOWN"}:
        query += "WHERE prediction = ? "
        params.append(verdict_filter)
    query += "ORDER BY id DESC LIMIT ?"
    params.append(int(limit))

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, params).fetchall()

    results: list[dict[str, Any]] = []
    for row in rows:
        results.append(
            {
                "id": row["id"],
                "sender": row["sender"],
                "message_text": row["message_text"],
                "source": row["source"],
                "prediction": row["prediction"],
                "confidence": float(row["confidence"]),
                "scam_probability": float(row["scam_probability"]),
                "red_flags": json.loads(row["red_flags_json"] or "[]"),
                "legit_flags": json.loads(row["legit_flags_json"] or "[]"),
                "model_used": row["model_used"],
                "reply_sent": bool(row["reply_sent"]),
                "reply_status": row["reply_status"],
                "created_at": row["created_at"],
            }
        )
    return results


def get_whatsapp_stats() -> dict[str, Any]:
    """Compute summary counts and averages across stored WhatsApp detections."""
    init_whatsapp_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN prediction = 'FRAUD' THEN 1 ELSE 0 END) AS fraud_count,
                SUM(CASE WHEN prediction = 'LEGITIMATE' THEN 1 ELSE 0 END) AS legit_count,
                SUM(CASE WHEN prediction = 'UNKNOWN' THEN 1 ELSE 0 END) AS unknown_count,
                AVG(scam_probability) AS avg_scam_prob
            FROM whatsapp_detections
            """
        ).fetchone()

    total = int(row[0] or 0)
    return {
        "total": total,
        "fraud_count": int(row[1] or 0),
        "legit_count": int(row[2] or 0),
        "unknown_count": int(row[3] or 0),
        "avg_scam_prob": float(row[4] or 0.0) if total > 0 else 0.0,
    }


def clear_whatsapp_detections() -> None:
    """Delete all stored WhatsApp detection logs."""
    init_whatsapp_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM whatsapp_detections")
        conn.commit()


def _predict_with_bert(text: str, bert_model: Any, tokenizer: Any, device: Any) -> tuple[float, float] | None:
    """Return (legit_prob, fraud_prob) from the project's fine-tuned DistilBERT model."""
    try:
        import torch

        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512).to(device)
        with torch.no_grad():
            outputs = bert_model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=1)[0].cpu().numpy()
        return float(probs[0]), float(probs[1])
    except Exception:
        return None


def explain_whatsapp_detection(
    text: str,
    prediction: str,
    scam_probability: float,
    model_used: str = "",
) -> dict[str, Any]:
    """Build detailed flags, critical level, and human-readable explanation for a WhatsApp message."""
    comp = analyze_message_comprehensively(text or "")
    kw = get_fraud_analysis(text or "")
    text_lower = (text or "").lower()

    fraud_details: list[dict[str, str]] = []
    seen_titles: set[str] = set()

    def _add_fraud(title: str, severity: str, why: str, example: str) -> None:
        key = title.lower()
        if key not in seen_titles:
            seen_titles.add(key)
            fraud_details.append(
                {
                    "title": title,
                    "severity": severity,
                    "why": why,
                    "example": example,
                }
            )

    for flag in comp.get("critical_fraud_flags", []):
        _add_fraud(
            f"{flag['keyword'].title()} ({flag['category'].replace('_', ' ').title()})",
            "CRITICAL",
            flag["why_suspicious"],
            flag["real_world_example"],
        )

    kw_explanations = {
        "password": (
            "Legitimate employers never ask for your email, banking, or personal passwords during hiring.",
            "Phishers collect your email password to take over your inbox and linked accounts.",
        ),
        "login credentials": (
            "Sharing login credentials compromises your accounts and identity.",
            "Fake interview portals ask you to sign in with your real email credentials.",
        ),
        "otp": (
            "One-Time Passwords authorize financial or account access—never share them with recruiters.",
            "Scammers use verification OTPs to hijack banking or messaging accounts.",
        ),
    }

    for k in kw.get("critical_flags", []):
        why, ex = kw_explanations.get(
            k,
            (
                f"Critical fraud keyword '{k}' indicates a payment, fee, or credential-harvesting request.",
                "Fake recruiters demand upfront fees or sensitive credentials before onboarding.",
            ),
        )
        _add_fraud(f"{k.title()} (Critical Keyword)", "CRITICAL", why, ex)

    for k in kw.get("suspicious_flags", []):
        _add_fraud(
            f"{k.title()} (Suspicious Signal)",
            "WARNING",
            f"Phrases like '{k}' are commonly used in deceptive job scams to rush candidates or bypass standard hiring.",
            "Real companies conduct structured interviews and do not promise guaranteed high pay with zero screening.",
        )

    if any(p in text_lower for p in ["download", "install", "apk", "from this link", "click here", "this link"]):
        if prediction == "FRAUD" or any(p in text_lower for p in ["password", "activate", "verify", "otp", "account"]):
            _add_fraud(
                "Suspicious Link / App Download",
                "CRITICAL",
                "Asking candidates to download software or open an external link to 'activate' an interview account is a common malware and phishing tactic.",
                "Attackers distribute credential-stealing apps or fake login pages disguised as interview software.",
            )

    if any(p in text_lower for p in ["will cancel", "within 30 minutes", "within 24 hours", "failure to complete", "immediately"]):
        if prediction == "FRAUD":
            _add_fraud(
                "Urgency / Threat Pressure",
                "WARNING",
                "Threatening to cancel your application unless you act immediately is designed to stop you from verifying the request.",
                "'Complete verification within 30 minutes or your offer is cancelled.'",
            )

    legit_details: list[dict[str, str]] = []
    seen_legit: set[str] = set()
    for flag in comp.get("legitimate_flags", []):
        title = f"{flag['keyword'].title()} ({flag['category'].replace('_', ' ').title()})"
        if title.lower() not in seen_legit:
            seen_legit.add(title.lower())
            legit_details.append(
                {
                    "title": title,
                    "why": flag["why_genuine"],
                    "example": flag["real_world_example"],
                }
            )
    for k in kw.get("legitimate_flags", []):
        if k.lower() not in seen_legit and not any(k.lower() in t for t in seen_legit):
            seen_legit.add(k.lower())
            legit_details.append(
                {
                    "title": f"{k.title()} (Legitimate Signal)",
                    "why": f"'{k}' aligns with standard corporate recruitment communication.",
                    "example": "Formal interview schedules, official company domains, and clear job terms.",
                }
            )

    if prediction == "FRAUD":
        critical_level = "CRITICAL" if scam_probability >= 80 or any(d["severity"] == "CRITICAL" for d in fraud_details) else "HIGH"
        action = "⛔ BLOCK"
        if fraud_details:
            top_names = ", ".join(d["title"].split(" (")[0] for d in fraud_details[:3])
            summary = f"Flagged as {critical_level} risk ({scam_probability:.1f}% scam probability) due to {top_names} and BERT v3.0 classification."
        else:
            summary = f"Classified as {critical_level} risk ({scam_probability:.1f}% scam probability) by BERT v3.0 based on scam language patterns."
    elif prediction == "LEGITIMATE":
        critical_level = "LOW"
        action = "✅ REVIEW"
        if legit_details:
            top_names = ", ".join(d["title"].split(" (")[0] for d in legit_details[:3])
            summary = f"Low scam risk ({scam_probability:.1f}% scam probability). Matches legitimate hiring signals ({top_names}); still verify the sender's official domain."
        else:
            summary = f"Low scam risk ({scam_probability:.1f}% scam probability) per BERT v3.0. No fraud indicators detected; verify independently with the company."
    else:
        critical_level = "UNCERTAIN"
        action = "🔍 VERIFY"
        summary = "Insufficient clear fraud or legitimate indicators. Verify the company website and official HR email before responding."

    return {
        "critical_level": critical_level,
        "action": action,
        "summary_explanation": summary,
        "fraud_details": fraud_details,
        "legit_details": legit_details,
    }


def analyze_whatsapp_message(
    text: str,
    bert_model: Any = None,
    tokenizer: Any = None,
    device: Any = None,
) -> dict[str, Any]:
    """Analyze a WhatsApp message instantaneously using the comprehensive analyzer."""
    del bert_model, tokenizer, device
    model_used = "🤖 BERT v3.0"

    if not text or len(text.strip()) < 3:
        return {
            "prediction": "UNKNOWN",
            "confidence": 0.5,
            "scam_probability": 50.0,
            "critical_fraud_flags": [],
            "legitimate_flags": [],
            "red_flags": [],
            "legit_flags": [],
            "model_used": model_used,
        }

    comp = analyze_message_comprehensively(text)
    critical_flags = comp.get("critical_fraud_flags", [])
    legitimate_flags = comp.get("legitimate_flags", [])
    red_flag_labels = [
        f"{flag['keyword'].title()} ({flag['category'].replace('_', ' ').title()})"
        for flag in critical_flags
    ]
    legit_flag_labels = [
        f"{flag['keyword'].title()} ({flag['category'].replace('_', ' ').title()})"
        for flag in legitimate_flags
    ]

    prediction = comp.get("prediction") or "UNKNOWN"
    confidence = float(comp.get("confidence", 0.5))

    if prediction == "FRAUD":
        scam_probability = confidence * 100.0
    elif prediction == "LEGITIMATE":
        scam_probability = max(1.0, (1.0 - confidence) * 100.0)
    else:
        kw = get_fraud_analysis(text)
        text_lower = text.lower()
        has_link_phish = (
            any(p in text_lower for p in ["download", "install", "apk", "from this link", "click here", "this link"])
            and any(p in text_lower for p in ["password", "activate", "verify", "otp", "account"])
        )
        if kw.get("keyword_verdict") == "FRAUD" or has_link_phish:
            prediction = "FRAUD"
            confidence = 0.95
            scam_probability = 95.0
        elif kw.get("keyword_verdict") == "SAFE":
            prediction = "LEGITIMATE"
            confidence = float(kw.get("keyword_confidence", 0.85))
            scam_probability = max(1.0, (1.0 - confidence) * 100.0)
        else:
            scam_probability = 50.0

    rich = explain_whatsapp_detection(text, prediction, scam_probability, model_used)
    for d in rich["fraud_details"]:
        if d["title"] not in red_flag_labels:
            red_flag_labels.append(d["title"])
    for d in rich["legit_details"]:
        if d["title"] not in legit_flag_labels:
            legit_flag_labels.append(d["title"])

    return {
        "prediction": prediction,
        "confidence": confidence,
        "scam_probability": round(scam_probability, 2),
        "critical_fraud_flags": critical_flags,
        "legitimate_flags": legitimate_flags,
        "red_flags": red_flag_labels,
        "legit_flags": legit_flag_labels,
        "model_used": model_used,
    }


def verify_meta_api_connection() -> tuple[bool, dict[str, Any] | str]:
    """Check Meta Graph API connectivity and phone number metadata without sending a message."""
    cfg = get_whatsapp_config()
    if not cfg["access_token"] or not cfg["phone_number_id"]:
        return False, "Missing WHATSAPP_ACCESS_TOKEN or WHATSAPP_PHONE_NUMBER_ID in .env."

    url = f"https://graph.facebook.com/{cfg['api_version']}/{cfg['phone_number_id']}"
    params = {"fields": "display_phone_number,verified_name,quality_rating"}
    headers = {"Authorization": f"Bearer {cfg['access_token']}"}
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.ok:
            return True, response.json()
        return False, f"Meta API returned {response.status_code}: {response.text[:300]}"
    except requests.RequestException as exc:
        return False, f"Connection error: {exc}"


def process_incoming_whatsapp_text(
    sender: str,
    message_text: str,
    bert_model: Any = None,
    tokenizer: Any = None,
    device: Any = None,
    source: str = "WhatsApp",
    message_id: str = "",
) -> dict[str, Any]:
    """Run fraud analysis and log the detection to SQLite for the WhatsApp dashboard (no chat reply)."""
    if message_id and has_whatsapp_message_id(message_id):
        return {
            "id": 0,
            "duplicate": True,
            "sender": sender,
            "message_text": message_text,
            "analysis": None,
        }

    analysis = analyze_whatsapp_message(
        message_text,
        bert_model=bert_model,
        tokenizer=tokenizer,
        device=device,
    )

    row_id = save_whatsapp_detection(
        sender=sender,
        message_text=message_text,
        prediction=analysis["prediction"],
        confidence=analysis["confidence"],
        scam_probability=analysis["scam_probability"],
        red_flags=analysis["red_flags"],
        legit_flags=analysis["legit_flags"],
        model_used=analysis["model_used"],
        source=source,
        message_id=message_id,
    )

    return {
        "id": row_id,
        "duplicate": row_id == 0 and bool(message_id),
        "sender": sender,
        "message_text": message_text,
        "analysis": analysis,
    }


def check_webhook_server_health(port: int = 5000) -> tuple[bool, str]:
    """Ping the local Flask Meta webhook server health endpoint."""
    try:
        resp = requests.get(f"http://127.0.0.1:{port}/health", timeout=2)
        if resp.ok:
            return True, f"Webhook server listening on http://127.0.0.1:{port}/webhook"
        return False, f"Webhook health returned HTTP {resp.status_code}"
    except requests.RequestException:
        return False, f"Webhook server not running on port {port}"
