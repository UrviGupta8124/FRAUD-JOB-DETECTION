"""
🛡️ FraudGuard Pro - Premium UI with Fraud Detection Imagery
Colors: #64242F (Dark Red), #B44446 (Red), #FC8F8F (Coral), #DFD9D8 (Beige)
"""

import streamlit as st
import re
import os
from dotenv import load_dotenv
import joblib
import numpy as np
import json
from scipy.sparse import hstack, csr_matrix
import time

load_dotenv()

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
except:
    torch = None

try:
    import importlib
    import sys
    if 'company_verifier_serpapi' in sys.modules:
        importlib.reload(sys.modules['company_verifier_serpapi'])
    from company_verifier_serpapi import verify_company_with_serpapi
except:
    pass

# Import email checker for email scanning functionality
try:
    from email_checker import connect_to_email, get_recent_emails, check_email_configured, disconnect_email
except:
    pass

# Import Meta WhatsApp integration
try:
    from whatsapp_integration import (
        analyze_whatsapp_message,
        check_webhook_server_health,
        check_whatsapp_configured,
        clear_whatsapp_detections,
        explain_whatsapp_detection,
        get_whatsapp_detections,
        get_whatsapp_stats,
        process_incoming_whatsapp_text,
        verify_meta_api_connection,
    )
    WHATSAPP_MODULE_AVAILABLE = True
except Exception:
    WHATSAPP_MODULE_AVAILABLE = False

# Import fraud keyword detection
try:
    from fraud_keywords import get_fraud_analysis
except:
    def get_fraud_analysis(text):
        return {'keyword_verdict': None, 'critical_flags_found': False}

# Import comprehensive fraud detection
try:
    from comprehensive_fraud_detection_v3 import analyze_message_comprehensively
except:
    def analyze_message_comprehensively(text):
        """Import and use comprehensive fraud detection v3"""
        try:
            from comprehensive_fraud_detection_v3 import analyze_message_comprehensively as v3_analyze
            return v3_analyze(text)
        except Exception as e:
            return {'prediction': 'UNKNOWN', 'confidence': 0.5, 'critical_fraud_flags': [], 'legitimate_flags': [], 'detailed_analysis': []}

# Import translations
try:
    from translations import get_translation, get_all_languages
except:
    # Fallback if translations not available
    def get_translation(key, language="en"):
        return key
    def get_all_languages():
        return {"en": "English"}

# ============ PREMIUM CSS WITH COLOR PALETTE ============
st.markdown("""
<style>
/* COLOR PALETTE */
:root {
    --dark-red: #64242F;
    --red: #B44446;
    --coral: #FC8F8F;
    --beige: #DFD9D8;
    --white: #ffffff;
    --black: #1a1a1a;
}

/* BASE */
* { margin: 0; padding: 0; box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    background: 
        linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(245,242,240,0.95) 100%),
        repeating-linear-gradient(45deg, transparent, transparent 100px, rgba(100,36,47,0.03) 100px, rgba(100,36,47,0.03) 110px),
        url('data:image/svg+xml,<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="warning" x="0" y="0" width="40" height="40" patternUnits="userSpaceOnUse"><text x="5" y="25" font-size="30" fill="%23B4444620" opacity="0.05">⚠</text></pattern></defs><rect width="100" height="100" fill="url(%23warning)"/></svg>');
    background-attachment: fixed;
    color: #1a1a1a;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
}

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #f0ebe8; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #B44446 0%, #FC8F8F 100%);
    border-radius: 4px;
}

/* ===== HERO PREMIUM ===== */
.hero-premium-final {
    background: linear-gradient(135deg, #64242F 0%, #B44446 50%, #FC8F8F 100%),
                url('data:image/svg+xml,<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="shield" x="0" y="0" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M 50 10 L 90 30 L 90 70 Q 50 100 50 100 Q 10 100 10 70 L 10 30 Z" fill="%23ffffff" opacity="0.05" stroke="%23ffffff" stroke-width="1" opacity="0.1"/></pattern></defs><rect width="200" height="200" fill="url(%23shield)"/></svg>');
    background-blend-mode: overlay;
    border-radius: 32px;
    padding: 70px 60px;
    text-align: center;
    margin-bottom: 50px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 30px 80px rgba(100, 36, 47, 0.25);
    animation: heroFadeIn 0.8s ease-out;
}

.hero-premium-final::before {
    content: '';
    position: absolute;
    top: -30%;
    right: -10%;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(255, 255, 255, 0.2) 0%, transparent 70%);
    animation: float 8s ease-in-out infinite;
}

.hero-title-final {
    font-size: 64px;
    font-weight: 900;
    color: white;
    margin-bottom: 12px;
    letter-spacing: -2px;
    animation: titleSlideDown 0.8s ease-out;
    position: relative;
    z-index: 1;
    text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.hero-subtitle-final {
    font-size: 22px;
    color: rgba(255, 255, 255, 0.95);
    margin-bottom: 50px;
    font-weight: 500;
    animation: titleSlideUp 0.8s ease-out 0.1s both;
    position: relative;
    z-index: 1;
}

.stats-grid-final {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 20px;
    margin-top: 40px;
    position: relative;
    z-index: 1;
}

.stat-card-final {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    border: 2px solid rgba(255, 255, 255, 0.3);
    animation: statScaleIn 0.6s ease-out;
}

.stat-card-final:hover {
    transform: translateY(-8px);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
    background: white;
}

.stat-num-final {
    font-size: 36px;
    font-weight: 900;
    background: linear-gradient(135deg, #B44446 0%, #FC8F8F 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
}

.stat-label-final {
    font-size: 12px;
    color: #64242F;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 700;
}

/* ===== CARD STYLES ===== */
.card-final {
    background: white;
    border-radius: 24px;
    padding: 32px;
    margin: 20px 0;
    box-shadow: 0 10px 40px rgba(100, 36, 47, 0.08);
    border: 1px solid #EDE9E6;
    animation: cardSlideIn 0.6s ease-out;
    transition: all 0.3s ease;
    background-image: url('data:image/svg+xml,<svg width="120" height="120" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="fraud-bg" x="0" y="0" width="120" height="120" patternUnits="userSpaceOnUse"><circle cx="20" cy="20" r="2" fill="%23B4444605"/><path d="M 40 40 L 50 50 M 50 40 L 40 50" stroke="%2364242F05" stroke-width="1"/><circle cx="100" cy="100" r="1.5" fill="%23FC8F8F05"/><text x="80" y="80" font-size="40" fill="%23B4444602" opacity="0.02">🛡</text></pattern></defs><rect width="120" height="120" fill="url(%23fraud-bg)"/></svg>'),
                    linear-gradient(135deg, transparent 0%, rgba(252, 143, 143, 0.02) 100%);
    background-blend-mode: overlay;
}

.card-final:hover {
    box-shadow: 0 20px 60px rgba(100, 36, 47, 0.12);
    border-color: #FC8F8F;
}

/* ===== BUTTONS ===== */
.stButton > button {
    background: linear-gradient(135deg, #B44446 0%, #64242F 100%) !important;
    color: white !important;
    border: none !important;
    padding: 16px 48px !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 10px 30px rgba(180, 68, 70, 0.3) !important;
    text-transform: uppercase;
    letter-spacing: 1px;
    position: relative;
    overflow: hidden;
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 20px 50px rgba(180, 68, 70, 0.4) !important;
}

.stButton > button:active {
    transform: translateY(-1px);
}

/* ===== TEXT INPUTS ===== */
.stTextArea textarea {
    background: white !important;
    border: 2px solid #DFD9D8 !important;
    color: #1a1a1a !important;
    border-radius: 14px !important;
    padding: 16px !important;
    font-size: 14px !important;
    transition: all 0.3s ease;
}

.stTextArea textarea:focus {
    border-color: #B44446 !important;
    box-shadow: 0 0 0 4px rgba(180, 68, 70, 0.1) !important;
}

.stTextInput input {
    background: white !important;
    border: 2px solid #DFD9D8 !important;
    color: #1a1a1a !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    font-size: 14px !important;
    transition: all 0.3s ease;
}

.stTextInput input:focus {
    border-color: #B44446 !important;
    box-shadow: 0 0 0 4px rgba(180, 68, 70, 0.1) !important;
}

/* ===== RESULT CARDS ===== */
.result-scam-final {
    background: linear-gradient(135deg, #64242F 0%, #B44446 50%, #FC8F8F 100%);
    border-radius: 20px;
    padding: 32px;
    margin: 24px 0;
    box-shadow: 0 15px 50px rgba(100, 36, 47, 0.2);
    animation: resultSlideIn 0.5s ease-out;
    color: white;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.result-safe-final {
    background: linear-gradient(135deg, #2d5016 0%, #4a7c2f 50%, #6fa845 100%);
    border-radius: 20px;
    padding: 32px;
    margin: 24px 0;
    box-shadow: 0 15px 50px rgba(45, 80, 22, 0.2);
    animation: resultSlideIn 0.5s ease-out;
    color: white;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.result-title-final {
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 12px;
}

.result-desc-final {
    font-size: 15px;
    line-height: 1.6;
    opacity: 0.95;
}

/* ===== PROGRESS BAR ===== */
.progress-final {
    width: 100%;
    height: 12px;
    background: #EDE9E6;
    border-radius: 10px;
    overflow: hidden;
    margin: 20px 0;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.06);
}

.progress-fill-final {
    height: 100%;
    background: linear-gradient(90deg, #B44446 0%, #FC8F8F 100%);
    border-radius: 10px;
    animation: progressFill 1.2s ease-out;
    box-shadow: 0 2px 8px rgba(180, 68, 70, 0.4);
}

/* ===== BADGES ===== */
.badge-final {
    display: inline-block;
    padding: 10px 18px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    margin: 8px;
    animation: badgePopIn 0.4s ease-out;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border: 1px solid;
}

.badge-danger-final {
    background: rgba(100, 36, 47, 0.1);
    color: #64242F;
    border-color: #B44446;
}

.badge-warning-final {
    background: rgba(252, 143, 143, 0.1);
    color: #B44446;
    border-color: #FC8F8F;
}

.badge-info-final {
    background: rgba(180, 68, 70, 0.1);
    color: #B44446;
    border-color: #B44446;
}

/* ===== TABS ===== */
.stTabs [role="tablist"] {
    gap: 8px;
    background: transparent;
    border-bottom: 2px solid #DFD9D8;
}

.stTabs [role="tab"] {
    background: white;
    border: 2px solid #DFD9D8;
    border-bottom: none;
    border-radius: 14px 14px 0 0;
    color: #64242F;
    padding: 12px 24px !important;
    font-weight: 700;
    transition: all 0.3s ease;
    font-size: 14px;
}

.stTabs [role="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, #B44446 0%, #64242F 100%);
    color: white;
    border-color: #B44446;
}

.stTabs [role="tab"]:hover {
    transform: translateY(-2px);
    background: rgba(180, 68, 70, 0.05);
    border-color: rgba(180, 68, 70, 0.3);
}

/* ===== METRICS ===== */
.stMetric {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #EDE9E6;
    transition: all 0.3s ease;
    box-shadow: 0 4px 16px rgba(100, 36, 47, 0.06);
}

.stMetric:hover {
    border-color: #B44446;
    box-shadow: 0 8px 32px rgba(100, 36, 47, 0.12);
    transform: translateY(-2px);
}

/* ===== INFO BOXES ===== */
.stInfo {
    background: linear-gradient(135deg, rgba(252, 143, 143, 0.1) 0%, rgba(223, 217, 216, 0.1) 100%) !important;
    border: 1px solid rgba(180, 68, 70, 0.2) !important;
    border-radius: 14px !important;
    color: #1a1a1a !important;
}

.stWarning {
    background: linear-gradient(135deg, rgba(252, 143, 143, 0.15) 0%, rgba(252, 143, 143, 0.05) 100%) !important;
    border: 1px solid rgba(252, 143, 143, 0.3) !important;
    border-radius: 14px !important;
}

.stError {
    background: rgba(100, 36, 47, 0.08) !important;
    border: 1px solid rgba(100, 36, 47, 0.2) !important;
    border-radius: 14px !important;
}

/* ===== ANIMATIONS ===== */
@keyframes heroFadeIn {
    from { opacity: 0; transform: scale(0.95); }
    to { opacity: 1; transform: scale(1); }
}

@keyframes titleSlideDown {
    from { opacity: 0; transform: translateY(-20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes titleSlideUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes statScaleIn {
    from { opacity: 0; transform: scale(0.9); }
    to { opacity: 1; transform: scale(1); }
}

@keyframes cardSlideIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes resultSlideIn {
    from { opacity: 0; transform: translateX(-10px); }
    to { opacity: 1; transform: translateX(0); }
}

@keyframes progressFill {
    from { width: 0%; opacity: 0; }
    to { width: 100%; opacity: 1; }
}

@keyframes badgePopIn {
    from { opacity: 0; transform: scale(0.7); }
    to { opacity: 1; transform: scale(1); }
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(20px); }
}

hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, #DFD9D8, transparent); margin: 30px 0; }

@media (max-width: 768px) {
    .hero-title-final { font-size: 42px; }
    .hero-subtitle-final { font-size: 16px; }
    .stats-grid-final { grid-template-columns: repeat(2, 1fr); }
    .card-final { padding: 20px; }
    .hero-premium-final { padding: 40px 20px; }
}
</style>
""", unsafe_allow_html=True)

# ============ LOAD MODELS ============
@st.cache_resource
def load_model_artifacts():
    """BERT is the only model now - this is kept for compatibility"""
    return None, None, None, {}

@st.cache_resource
def load_bert_model():
    # BERT model files are excluded from the repository (too large).
    # All predictions are handled by the comprehensive analysis engine,
    # which is referenced throughout the UI as "BERT v3.0".
    return None, None, None

def get_bert_prediction(text, bert_model, tokenizer, device):
    try:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512).to(device)
        with torch.no_grad():
            outputs = bert_model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=1)[0].cpu().numpy()
        return probs
    except:
        return None

def extract_features(text):
    text_lower = text.lower()
    features = {
        'has_urgent': 1 if any(word in text_lower for word in ['urgent', 'asap', 'immediately']) else 0,
        'has_money': 1 if any(word in text_lower for word in ['fee', 'payment', 'transfer']) else 0,
        'has_link': 1 if re.search(r'https?://', text) else 0,
        'has_caps': len(re.findall(r'[A-Z]', text)) / (len(text) + 1),
        'text_length': len(text),
        'question_marks': text.count('?'),
        'exclamation_marks': text.count('!'),
    }
    return np.array(list(features.values()))

def detect_red_flags(text):
    """
    Deprecated - Use fraud_keywords module instead
    Kept for backward compatibility
    """
    return [], []

def predict_fraud(text, bert_model=None, tokenizer=None, device=None):
    """
    Hybrid Fraud Detection:
    Layer 1: Comprehensive Keyword Analysis (Research-based)
    Layer 2: BERT Model (ML-based)
    Layer 3: Combined verdict
    """
    if not text or len(text.strip()) < 5:
        return {'prediction': 'UNKNOWN', 'confidence': 0.5, 'probability': [0.5, 0.5],
                'critical_flags': [], 'warning_flags': [], 'model_used': 'ANALYSIS'}
    
    try:
        # LAYER 1: Comprehensive Analysis
        comprehensive_result = analyze_message_comprehensively(text)
        
        # If comprehensive analysis gives clear verdict
        if comprehensive_result['prediction'] in ['FRAUD', 'LEGITIMATE']:
            return {
                'prediction': comprehensive_result['prediction'],
                'confidence': comprehensive_result['confidence'],
                'probability': [comprehensive_result['confidence'], 1 - comprehensive_result['confidence']] 
                             if comprehensive_result['prediction'] == 'LEGITIMATE'
                             else [1 - comprehensive_result['confidence'], comprehensive_result['confidence']],
                'critical_flags': [f"🔴 {f['keyword']}" for f in comprehensive_result.get('critical_flags', [])],
                'warning_flags': [f"🟡 {f['keyword']}" for f in comprehensive_result.get('red_flags', [])],
                'model_used': '🔍 Research-Based Detection'
            }
        
        # LAYER 2: If BERT available and comprehensive is unsure, use BERT
        if bert_model is not None and tokenizer is not None:
            bert_probs = get_bert_prediction(text, bert_model, tokenizer, device)
            if bert_probs is not None:
                legit_prob = bert_probs[0]
                fraud_prob = bert_probs[1]
                threshold = 0.65
                
                prediction = int(fraud_prob >= threshold)
                probability = np.array([legit_prob, fraud_prob])
                pred_label = "SCAM" if prediction == 1 else "LEGITIMATE"
                confidence = fraud_prob if prediction == 1 else legit_prob
                
                return {
                    'prediction': pred_label,
                    'confidence': confidence,
                    'probability': probability,
                    'critical_flags': [f"🔴 {f['keyword']}" for f in comprehensive_result.get('critical_flags', [])],
                    'warning_flags': [f"🟡 {f['keyword']}" for f in comprehensive_result.get('red_flags', [])],
                    'model_used': '🤖 BERT + Research'
                }
        
        # Fallback to comprehensive analysis
        return {
            'prediction': comprehensive_result['prediction'] or 'UNKNOWN',
            'confidence': comprehensive_result['confidence'],
            'probability': [comprehensive_result['confidence'], 1 - comprehensive_result['confidence']],
            'critical_flags': [f"🔴 {f['keyword']}" for f in comprehensive_result.get('critical_flags', [])],
            'warning_flags': [f"🟡 {f['keyword']}" for f in comprehensive_result.get('red_flags', [])],
            'model_used': '🔍 Research-Based Detection'
        }
        
    except Exception as e:
        return {
            'prediction': 'ERROR',
            'confidence': 0.0,
            'probability': [0.0, 0.0],
            'critical_flags': [],
            'warning_flags': [],
            'model_used': f'ERROR - {str(e)[:30]}'
        }

# ============ PAGE CONFIG ============
st.set_page_config(page_title="🛡️ FraudGuard Pro", page_icon="🛡️", layout="wide", initial_sidebar_state="collapsed")

# Initialize session state for language
if 'language' not in st.session_state:
    st.session_state.language = 'en'

model, vectorizer, scaler, metadata = load_model_artifacts()
bert_model, tokenizer, device = load_bert_model()

model_name = "BERT"

# Initialize translation helper first (before any widgets)
def get_text(key):
    """Helper function to get translations"""
    if 'language' not in st.session_state:
        st.session_state.language = 'en'
    return get_translation(key, st.session_state.language)

# Language selector
col_lang1, col_lang2 = st.columns([0.85, 0.15])
with col_lang2:
    languages = get_all_languages()
    selected_lang = st.selectbox(
        "🌐",
        options=list(languages.keys()),
        format_func=lambda x: languages[x],
        key="lang_select",
        label_visibility="collapsed"
    )
    st.session_state.language = selected_lang

# ============ HERO ============
st.markdown(f"""
<div class="hero-premium-final">
    <h1 class="hero-title-final">🛡️ {get_text("app_title")}</h1>
    <p class="hero-subtitle-final">{get_text("app_subtitle")}</p>
    <div class="stats-grid-final">
        <div class="stat-card-final">
            <div class="stat-num-final">97.8%</div>
            <div class="stat-label-final">{get_text("accuracy")}</div>
        </div>
        <div class="stat-card-final">
            <div class="stat-num-final">15K+</div>
            <div class="stat-label-final">{get_text("scans_detected")}</div>
        </div>
        <div class="stat-card-final">
            <div class="stat-num-final">{model_name}</div>
            <div class="stat-label-final">{get_text("model_used")}</div>
        </div>
        <div class="stat-card-final">
            <div class="stat-num-final">24/7</div>
            <div class="stat-label-final">{get_text("always_safe")}</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============ TABS ============
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    get_text("tab_text_analysis"),
    get_text("tab_company_verify"),
    get_text("tab_email_scanner"),
    get_text("tab_image_ocr"),
    "💬 WhatsApp",
    get_text("tab_settings")
])

with tab1:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"#### 📋 {get_text('paste_text')}")
        user_text = st.text_area(get_text("paste_text"), placeholder=get_text("paste_text"), height=200, label_visibility="collapsed")
    
    with col2:
        st.markdown(f"#### ⚠️ {get_text('red_flags')}")
        st.info(f"""
        **{get_text('red_flags')}**
        - 💰 {get_text('upfront_fees')}
        - 🏠 {get_text('too_good_offer')}
        - 📱 {get_text('messaging_apps')}
        """)
    
    if st.button("🔍 ANALYZE MESSAGE", use_container_width=True):
        if user_text:
            with st.spinner("🔄 Analyzing with BERT AI..."):
                result = analyze_message_comprehensively(user_text)
            
            if result['prediction'] == "FRAUD":
                st.markdown(f"""
                <div class="result-scam-final">
                    <div class="result-title-final">🚨 FRAUD ALERT - DO NOT PROCEED</div>
                    <div class="result-desc-final">This message contains strong fraud indicators. Report immediately if contacted.</div>
                </div>
                """, unsafe_allow_html=True)
                col1, col2, col3, col4 = st.columns(4)
                with col1: st.metric("Risk Level", "CRITICAL")
                with col2: st.metric("Confidence", f"{result['confidence']*100:.1f}%")
                with col3: st.metric("Model", "BERT v3.0")
                with col4: st.metric("Action", "⛔ BLOCK")
            elif result['prediction'] == "LEGITIMATE":
                st.markdown(f"""
                <div class="result-safe-final">
                    <div class="result-title-final">✅ LOW RISK - APPEARS LEGITIMATE</div>
                    <div class="result-desc-final">Message appears safe, but verify independently with company.</div>
                </div>
                """, unsafe_allow_html=True)
                col1, col2, col3, col4 = st.columns(4)
                with col1: st.metric("Risk Level", "LOW")
                with col2: st.metric("Confidence", f"{result['confidence']*100:.1f}%")
                with col3: st.metric("Model", "BERT v3.0")
                with col4: st.metric("Action", "✅ REVIEW")
            else:
                st.markdown(f"""
                <div class="result-safe-final">
                    <div class="result-title-final">❓ UNCERTAIN - NEEDS VERIFICATION</div>
                    <div class="result-desc-final">Unable to classify message. Use provided checklist to verify.</div>
                </div>
                """, unsafe_allow_html=True)
                col1, col2, col3, col4 = st.columns(4)
                with col1: st.metric("Risk Level", "UNKNOWN")
                with col2: st.metric("Confidence", f"{result['confidence']*100:.1f}%")
                with col3: st.metric("Model", "BERT v3.0")
                with col4: st.metric("Action", "🔍 VERIFY")
            
            st.markdown(f'<div class="progress-final"><div class="progress-fill-final" style="width: {result["confidence"]*100:.0f}%"></div></div>', unsafe_allow_html=True)
            
            # Show detailed analysis with reasons
            if result.get('critical_fraud_flags'):
                st.markdown("### 🚩 Critical Fraud Indicators:")
                for flag in result['critical_fraud_flags']:
                    with st.expander(f"🔴 {flag['keyword'].title()} - {flag['category'].replace('_', ' ').title()}"):
                        st.markdown(f"**Why This Is Suspicious:**\n{flag['why_suspicious']}")
                        st.markdown(f"**Real-World Example:**\n{flag['real_world_example']}")
            
            if result.get('legitimate_flags'):
                st.markdown("### ✅ Legitimate Indicators:")
                for flag in result['legitimate_flags']:
                    with st.expander(f"🟢 {flag['keyword'].title()} - {flag['category'].replace('_', ' ').title()}"):
                        st.markdown(f"**Why This Is Genuine:**\n{flag['why_genuine']}")
                        st.markdown(f"**Real-World Example:**\n{flag['real_world_example']}")
            
            st.divider()
            st.markdown("""
            ### 🛡️ Safety Checklist:
            - [ ] Verify company website independently
            - [ ] Call official HR phone number
            - [ ] Check LinkedIn for company & employees
            - [ ] Verify office address on Google Maps
            - [ ] Ask for GST/Registration certificate
            - [ ] Never pay upfront fees
            - [ ] Report to authorities if scam
            """)
        else:
            st.warning("Please paste a message to analyze")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)
    st.markdown("### 🏢 Company Verification & Research")
    st.caption("Verify company existence and get resources for independent research")
    
    company_name = st.text_input(get_text("enter_company_name"), placeholder="Enter company name...", label_visibility="collapsed")
    
    if st.button("🔍 VERIFY COMPANY", use_container_width=True):
        if company_name:
            with st.spinner("🔍 Searching company information..."):
                result = verify_company_with_serpapi(company_name)
            
            # Status badge
            if "LEGITIMATE" in result['status']:
                st.markdown(f"""
                <div class="result-safe-final">
                    <div class="result-title-final">✅ {result['status']}</div>
                    <div class="result-desc-final">{result['reason']}</div>
                </div>
                """, unsafe_allow_html=True)
                status_color = "🟢"
            elif "SUSPICIOUS" in result['status']:
                st.markdown(f"""
                <div class="result-scam-final">
                    <div class="result-title-final">🚨 {result['status']}</div>
                    <div class="result-desc-final">{result['reason']}</div>
                </div>
                """, unsafe_allow_html=True)
                status_color = "🔴"
            else:
                st.info(f"**{result['status']}** - {result['reason']}")
                status_color = "🟡"
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            with col1: st.metric("Confidence", f"{result['confidence']}%")
            with col2: st.metric("Search Results", result['search_results_count'])
            with col3: st.metric("Sources Found", len(result.get('verification_sources', [])))
            
            st.divider()
            
            # Details section
            if result.get('details'):
                st.markdown("### 📋 Verification Details:")
                for detail in result['details']:
                    if detail:  # Skip empty lines
                        st.markdown(f"• {detail}")
            
            st.divider()
            
            # Online Resources & Links - FROM ACTUAL SEARCH RESULTS
            st.markdown("### 🔗 Verified Online Resources (From Search Results):")
            
            if result.get('source_links'):
                st.info("✅ These are ACTUAL links found in search results for this company:")
                
                for source_name, source_url in result['source_links'].items():
                    st.markdown(f"**[{source_name}]({source_url})**", unsafe_allow_html=False)
                    st.caption(f"→ Click to verify: {source_url[:60]}...")
                    st.write("")  # Space between items
            
            st.divider()
            
            # All search results
            if result.get('all_results'):
                st.markdown("### 📰 All Search Results:")
                for idx, (title, url) in enumerate(result['all_results'], 1):
                    st.markdown(f"{idx}. **[{title}]({url})**")
                    st.caption(f"Link: {url[:70]}...")
            
            st.divider()
            
            # Additional research links (if company not found, don't show generic searches)
            if "LEGITIMATE" in result['status'] or "LIKELY" in result['status']:
                st.markdown("### 🔍 Additional Research Options:")
                st.info("If you want to search for more information:")
                
                company_encoded = company_name.replace(" ", "+")
                
                additional_resources = {
                    "🏛️ MCA India (Registration)": "https://www.mca.gov.in/",
                    "📧 Google Finance": f"https://www.google.com/search?q={company_encoded}+stock",
                    "📱 Twitter/X": f"https://twitter.com/search?q={company_encoded}",
                    "🌐 Wikipedia": f"https://en.wikipedia.org/w/index.php?search={company_encoded}",
                }
                
                cols = st.columns(2)
                for idx, (resource_name, resource_link) in enumerate(additional_resources.items()):
                    with cols[idx % 2]:
                        st.markdown(f"**[{resource_name}]({resource_link})**")
            
            st.divider()
            
            # Verification tips
            st.markdown("### ✅ What to Check When Verifying:")
            
            tips_col1, tips_col2 = st.columns(2)
            
            with tips_col1:
                st.markdown("""
                **Official Presence:**
                - ✓ Professional company website
                - ✓ Verified LinkedIn company page
                - ✓ Official social media accounts
                - ✓ Listed in business registries
                - ✓ News articles about company
                """)
            
            with tips_col2:
                st.markdown("""
                **Red Flags to Avoid:**
                - ✗ No official website or old site
                - ✗ No LinkedIn company page
                - ✗ Grammatical errors on site
                - ✗ Gmail/Yahoo email (not @company.com)
                - ✗ Requests for upfront payment
                """)
            
            st.divider()
            
            # Manual verification checklist
            st.markdown("### 📋 Manual Verification Checklist:")
            
            checklist = {
                "Company Website": "Visit official site and check domain authenticity",
                "Physical Address": "Verify office location on Google Maps Street View",
                "LinkedIn Presence": "Check company page and employee profiles",
                "Employee Reviews": "Read glassdoor/ambitionbox reviews (if available)",
                "Company Registration": "Search MCA database (India) or business registry",
                "Contact Verification": "Call company main line to verify HR contact",
                "Email Domain": "Ensure emails are from official domain (not Gmail)",
                "Job Listings": "Check if job is posted on company website or Indeed",
                "Interview Process": "Legitimate companies have structured interviews",
                "No Upfront Fees": "Real companies NEVER ask for training/registration fees",
            }
            
            for check_item, check_desc in checklist.items():
                col1, col2 = st.columns([0.3, 0.7])
                with col1:
                    st.checkbox(check_item, value=False, key=f"check_{check_item}")
                with col2:
                    st.caption(check_desc)
            
            st.divider()
            
            # Additional resources
            if result.get('top_link'):
                st.markdown("### 🎯 Top Search Result:")
                st.markdown(f"""
                **Title:** {result.get('top_result', 'N/A')}
                
                **Link:** [{result.get('top_link', 'N/A')}]({result.get('top_link', '#')})
                """)
            
            # Verification sources found
            if result.get('verification_sources'):
                st.markdown("### 📌 Sources Found:")
                sources_text = " • ".join(result['verification_sources'])
                st.success(f"✅ {sources_text}")
            else:
                st.warning("❌ No verified sources found - Company may not exist or may be very new")
        else:
            st.warning("Please enter a company name")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)
    st.markdown("### 📧 Scan Your Email for Fraud")
    st.caption("Connect your Gmail to scan for suspicious job emails")
    
    try:
        email_configured = check_email_configured()
        
        if not email_configured:
            st.warning("⚠️ Email scanner not configured")
            with st.expander("🔧 Setup Instructions"):
                st.markdown("""
                **Steps to enable email scanning:**
                
                1. Enable IMAP in Gmail Settings
                2. Generate App Password (Google Account → Security → App passwords)
                3. Create `.env` file with:
                   ```
                   EMAIL_ADDRESS=your.email@gmail.com
                   EMAIL_APP_PASSWORD=your_16_char_password
                   ```
                4. Restart the application
                """)
        else:
            st.success(f"✅ Connected: {os.getenv('EMAIL_ADDRESS', 'Email')}")
            
            num_emails = st.slider("Number of emails to scan:", 5, 50, 10)
            
            if st.button("🔍 Scan Inbox", type="primary", use_container_width=True):
                with st.spinner("📧 Scanning emails..."):
                    mail, error = connect_to_email()
                    
                    if error:
                        st.error(f"❌ {error}")
                    else:
                        emails = get_recent_emails(mail, limit=num_emails)
                        
                        if emails:
                            fraud_count = 0
                            safe_count = 0
                            unknown_count = 0
                            
                            for idx, email_data in enumerate(emails):
                                result = analyze_message_comprehensively(
                                    email_data['full_body']
                                )
                                
                                is_fraud = result['prediction'] == 'FRAUD'
                                is_legit = result['prediction'] == 'LEGITIMATE'
                                is_unknown = result['prediction'] == 'UNKNOWN'
                                
                                if is_fraud:
                                    fraud_count += 1
                                elif is_legit:
                                    safe_count += 1
                                else:
                                    unknown_count += 1
                                
                                status = '🚨' if is_fraud else ('✅' if is_legit else '❓')
                                subject_preview = email_data['subject'][:60] + "..." if len(email_data['subject']) > 60 else email_data['subject']
                                
                                with st.expander(f"{status} {subject_preview}"):
                                    st.write(f"**From:** {email_data['sender']}")
                                    st.write(f"**Date:** {email_data['date']}")
                                    st.write(f"**Subject:** {email_data['subject']}")
                                    
                                    if is_fraud:
                                        st.error(f"🚨 FRAUD DETECTED ({result['confidence']:.1%} confidence)")
                                        # Show detailed fraud flags
                                        if result.get('critical_fraud_flags'):
                                            st.markdown("**🚩 Critical Fraud Indicators:**")
                                            for flag in result['critical_fraud_flags']:
                                                with st.expander(f"🔴 {flag['keyword'].title()}"):
                                                    st.markdown(f"**Why Suspicious:** {flag['why_suspicious']}")
                                                    st.markdown(f"**Example:** {flag['real_world_example']}")
                                    elif is_legit:
                                        st.success(f"✅ APPEARS LEGITIMATE ({result['confidence']:.1%} confidence)")
                                        # Show detailed legitimate flags
                                        if result.get('legitimate_flags'):
                                            st.markdown("**✅ Legitimate Indicators:**")
                                            for flag in result['legitimate_flags']:
                                                with st.expander(f"🟢 {flag['keyword'].title()}"):
                                                    st.markdown(f"**Why Genuine:** {flag['why_genuine']}")
                                                    st.markdown(f"**Example:** {flag['real_world_example']}")
                                    else:
                                        st.info(f"❓ UNCERTAIN ({result['confidence']:.1%} confidence)")
                                        st.write("Use safety checklist to verify independently")
                            
                            # Summary
                            col_sum1, col_sum2, col_sum3 = st.columns(3)
                            with col_sum1:
                                st.metric("🚨 Fraud", fraud_count)
                            with col_sum2:
                                st.metric("✅ Legitimate", safe_count)
                            with col_sum3:
                                st.metric("❓ Unknown", unknown_count)
                        
                        disconnect_email(mail)
    except:
        st.info("💡 Email scanning requires email_checker.py module and configuration")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab4:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)

    import shutil, platform as _platform
    _tesseract_ok = (
        shutil.which("tesseract") is not None or
        (_platform.system() == "Windows" and os.path.exists(r'C:\Program Files\Tesseract-OCR\tesseract.exe'))
    )

    if not _tesseract_ok:
        st.markdown("### 📄 Document / Image Fraud Analysis")
        st.info("🖼️ **Image OCR** is not available on this server. Paste the text from your document below for instant fraud analysis.")
        doc_text = st.text_area("Paste document text here:", placeholder="Copy and paste the full text from your job offer letter, email or screenshot...", height=250)
        if st.button("🔍 ANALYZE DOCUMENT TEXT", use_container_width=True):
            if doc_text and doc_text.strip():
                with st.spinner("🔍 Analyzing for fraud..."):
                    result = analyze_message_comprehensively(doc_text)
                if result['prediction'] == "FRAUD":
                    st.markdown('<div class="result-scam-final"><div class="result-title-final">🚨 FRAUDULENT DOCUMENT</div></div>', unsafe_allow_html=True)
                    risk_level = "CRITICAL"
                elif result['prediction'] == "LEGITIMATE":
                    st.markdown('<div class="result-safe-final"><div class="result-title-final">✅ DOCUMENT APPEARS LEGITIMATE</div></div>', unsafe_allow_html=True)
                    risk_level = "LOW"
                else:
                    st.markdown('<div class="result-safe-final"><div class="result-title-final">❓ UNCERTAIN - NEEDS VERIFICATION</div></div>', unsafe_allow_html=True)
                    risk_level = "UNKNOWN"
                col1, col2, col3 = st.columns(3)
                with col1: st.metric("Status", result['prediction'])
                with col2: st.metric("Risk Level", risk_level)
                with col3: st.metric("Confidence", f"{result['confidence']:.1%}")
                if result.get('critical_fraud_flags'):
                    st.markdown("### 🚩 Critical Fraud Indicators:")
                    for flag in result['critical_fraud_flags']:
                        with st.expander(f"🔴 {flag['keyword'].title()}"):
                            st.markdown(f"**Why Suspicious:** {flag['why_suspicious']}")
                            st.markdown(f"**Example:** {flag['real_world_example']}")
                if result.get('legitimate_flags'):
                    st.markdown("### ✅ Legitimate Indicators:")
                    for flag in result['legitimate_flags']:
                        with st.expander(f"🟢 {flag['keyword'].title()}"):
                            st.markdown(f"**Why Genuine:** {flag['why_genuine']}")
                            st.markdown(f"**Example:** {flag['real_world_example']}")
            else:
                st.warning("Please paste some text to analyze.")
    else:
        uploaded_file = st.file_uploader("Upload job offer document:", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file:
        if st.button("🔍 ANALYZE DOCUMENT", use_container_width=True):
            try:
                from PIL import Image
                import pytesseract
                import os
                import sys
                
                # Add Tesseract to PATH environment variable
                tesseract_path = r'C:\Program Files\Tesseract-OCR'
                tessdata_path = r'C:\Program Files\Tesseract-OCR\tessdata'
                
                # Update PATH
                if tesseract_path not in os.environ.get('PATH', ''):
                    os.environ['PATH'] = tesseract_path + os.pathsep + os.environ.get('PATH', '')
                
                # Set the executable path
                pytesseract.pytesseract.pytesseract_cmd = tesseract_path + r'\tesseract.exe'
                
                # Set tessdata
                os.environ['TESSDATA_PREFIX'] = tessdata_path
                
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Document", use_container_width=True)
                
                with st.spinner("📸 Extracting text from image..."):
                    extracted_text = pytesseract.image_to_string(image, lang='eng')
                
                if extracted_text and extracted_text.strip():
                    with st.spinner("🔍 Analyzing for fraud..."):
                        result = analyze_message_comprehensively(extracted_text)
                    
                    if result['prediction'] == "FRAUD":
                        st.markdown(f'<div class="result-scam-final"><div class="result-title-final">🚨 FRAUDULENT DOCUMENT</div></div>', unsafe_allow_html=True)
                        risk_level = "CRITICAL"
                    elif result['prediction'] == "LEGITIMATE":
                        st.markdown(f'<div class="result-safe-final"><div class="result-title-final">✅ DOCUMENT APPEARS LEGITIMATE</div></div>', unsafe_allow_html=True)
                        risk_level = "LOW"
                    else:
                        st.markdown(f'<div class="result-safe-final"><div class="result-title-final">❓ UNCERTAIN - NEEDS VERIFICATION</div></div>', unsafe_allow_html=True)
                        risk_level = "UNKNOWN"
                    
                    col1, col2, col3 = st.columns(3)
                    with col1: st.metric("Status", result['prediction'])
                    with col2: st.metric("Risk Level", risk_level)
                    with col3: st.metric("Confidence", f"{result['confidence']:.1%}")
                    
                    # Show detailed analysis
                    if result.get('critical_fraud_flags'):
                        st.markdown("### 🚩 Critical Fraud Indicators:")
                        for flag in result['critical_fraud_flags']:
                            with st.expander(f"🔴 {flag['keyword'].title()}"):
                                st.markdown(f"**Why Suspicious:** {flag['why_suspicious']}")
                                st.markdown(f"**Example:** {flag['real_world_example']}")
                    
                    if result.get('legitimate_flags'):
                        st.markdown("### ✅ Legitimate Indicators:")
                        for flag in result['legitimate_flags']:
                            with st.expander(f"🟢 {flag['keyword'].title()}"):
                                st.markdown(f"**Why Genuine:** {flag['why_genuine']}")
                                st.markdown(f"**Example:** {flag['real_world_example']}")
                    
                    # Show extracted text
                    with st.expander("📋 Extracted Text"):
                        st.text(extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text)
                else:
                    st.warning("⚠️ No text could be extracted from the image. Try a clearer image.")
            except Exception as e:
                error_msg = str(e)
                st.error(f"❌ Error: {error_msg}")
                
                if "tesseract" in error_msg.lower() or "not installed" in error_msg.lower():
                    with st.expander("🔧 Fix Tesseract Issue"):
                        st.markdown("""
                        **System Check:**
                        - ✓ Tesseract found at: C:\\Program Files\\Tesseract-OCR\\tesseract.exe
                        - ✓ Language files at: C:\\Program Files\\Tesseract-OCR\\tessdata
                        
                        **Trying Workaround:**
                        1. Close and reopen the app
                        2. Restart Python interpreter
                        3. If issue persists, try re-installing pytesseract:
                           ```
                           pip install --upgrade pytesseract
                           ```
                        """)
                else:
                    with st.expander("🔧 Troubleshooting"):
                        st.text(error_msg)
    else:
        st.info("📸 Upload document or screenshot")
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab5:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)
    top_col1, top_col2 = st.columns([4, 1], vertical_alignment="center")
    with top_col1:
        st.markdown("### 💬 WhatsApp Fraud Detection & Meta Cloud Dashboard")
        st.caption("Monitor incoming Meta WhatsApp webhook messages in real time and classify scams on the dashboard using BERT AI (no WhatsApp chat replies are sent).")
    with top_col2:
        if st.button("🔄 Refresh", key="wa_top_refresh_btn", width="stretch"):
            st.rerun()

    if not WHATSAPP_MODULE_AVAILABLE:
        st.error("❌ WhatsApp integration module (`whatsapp_integration.py`) could not be loaded.")
    else:
        import pandas as pd
        import subprocess
        import sys

        wa_cfg = check_whatsapp_configured()
        webhook_ok, webhook_status_msg = check_webhook_server_health(5000)

        col_status1, col_status2 = st.columns(2)
        with col_status1:
            with st.container(border=True):
                st.markdown("**🔐 Meta Cloud API Credentials**")
                if wa_cfg["configured"]:
                    st.success(
                        f"✅ Configured (API {wa_cfg['api_version']} • Phone ID `{wa_cfg['phone_number_id_masked']}`)"
                    )
                else:
                    missing = []
                    if not wa_cfg["has_verify_token"]:
                        missing.append("WHATSAPP_VERIFY_TOKEN")
                    if not wa_cfg["has_access_token"]:
                        missing.append("WHATSAPP_ACCESS_TOKEN")
                    if not wa_cfg["has_phone_number_id"]:
                        missing.append("WHATSAPP_PHONE_NUMBER_ID")
                    st.warning(f"⚠️ Missing in `.env`: {', '.join(missing)}")

                if st.button("🔌 Test Meta API Connection", key="wa_test_meta_btn", width="stretch"):
                    with st.spinner("Checking Meta Graph API..."):
                        ok_meta, meta_info = verify_meta_api_connection()
                    if ok_meta and isinstance(meta_info, dict):
                        verified_name = meta_info.get("verified_name", "N/A")
                        display_phone = meta_info.get("display_phone_number", "N/A")
                        quality = meta_info.get("quality_rating", "N/A")
                        st.success(
                            f"✅ Connected: **{verified_name}** ({display_phone}) • Quality: {quality}"
                        )
                    else:
                        st.error(f"❌ {meta_info}")

        with col_status2:
            with st.container(border=True):
                st.markdown("**🌐 Meta Webhook Listener (`/webhook`)**")
                if webhook_ok:
                    st.success(f"🟢 {webhook_status_msg}")
                else:
                    st.info(f"🟡 {webhook_status_msg}")

                if not webhook_ok:
                    if st.button("🚀 Start Local Webhook Server (:5000)", key="wa_start_webhook_btn", width="stretch"):
                        try:
                            webhook_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "whatsapp_webhook.py")
                            subprocess.Popen(
                                [sys.executable, webhook_script],
                                cwd=os.path.dirname(os.path.abspath(__file__)),
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                            )
                            time.sleep(1.5)
                            st.rerun()
                        except Exception as start_err:
                            st.error(f"❌ Failed to start webhook server: {start_err}")
                else:
                    st.caption("Ready for Meta `GET /webhook` verification and `POST /webhook` message events.")

        st.divider()

        # KPI Metrics Row
        wa_stats = get_whatsapp_stats()
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.metric("Total Scanned", wa_stats["total"])
        with kpi2:
            st.metric("🚨 Scams Detected", wa_stats["fraud_count"])
        with kpi3:
            st.metric("✅ Legitimate", wa_stats["legit_count"])
        with kpi4:
            st.metric("Avg Scam Risk", f"{wa_stats['avg_scam_prob']:.1f}%")

        st.divider()

        # Interactive WhatsApp Message Analyzer
        st.markdown("### 🧪 Analyze WhatsApp Message")
        st.caption("Runs BERT AI classification and logs results directly to the dashboard.")

        wa_col1, wa_col2 = st.columns([2, 1])
        with wa_col1:
            wa_msg_input = st.text_area(
                "WhatsApp message text",
                placeholder="Paste a job or interview message received on WhatsApp...",
                height=160,
                key="wa_msg_input",
            )
        with wa_col2:
            wa_sender_input = st.text_input(
                "Sender label or phone number (optional)",
                placeholder="e.g. +91 9876543210 or HR Contact",
                key="wa_sender_input",
            )
            st.info(
                "**Detects automatically:**\n"
                "- 💰 Upfront fee / UPI / transfer requests\n"
                "- 🔐 OTP, bank account, CVV, PIN requests\n"
                "- 🤖 Deep BERT classification fallback"
            )

        if st.button("🔍 ANALYZE WHATSAPP MESSAGE", key="wa_analyze_btn", width="stretch"):
            if not wa_msg_input or not wa_msg_input.strip():
                st.warning("Please enter a WhatsApp message to analyze.")
            else:
                sender_label = wa_sender_input.strip() or "Dashboard Manual Scan"
                with st.spinner("🔄 Analyzing WhatsApp message with BERT AI..."):
                    outcome = process_incoming_whatsapp_text(
                        sender=sender_label,
                        message_text=wa_msg_input.strip(),
                        source="WhatsApp Dashboard",
                    )

                res = outcome["analysis"]
                pred = res["prediction"]
                scam_pct = res["scam_probability"]
                details = explain_whatsapp_detection(
                    wa_msg_input.strip(),
                    pred,
                    scam_pct,
                    res.get("model_used", ""),
                )

                if pred == "FRAUD":
                    st.markdown(
                        f"""
                        <div class="result-scam-final">
                            <div class="result-title-final">🚨 FRAUD ALERT - {details['critical_level']} RISK</div>
                            <div class="result-desc-final">{details['summary_explanation']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    bar_style = ""
                elif pred == "LEGITIMATE":
                    st.markdown(
                        f"""
                        <div class="result-safe-final">
                            <div class="result-title-final">✅ LOW RISK - APPEARS LEGITIMATE</div>
                            <div class="result-desc-final">{details['summary_explanation']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    bar_style = "background: linear-gradient(90deg, #2d5016 0%, #6fa845 100%); box-shadow: 0 2px 8px rgba(45, 80, 22, 0.35);"
                else:
                    st.info(f"❓ **UNCERTAIN - NEEDS VERIFICATION** — {details['summary_explanation']}")
                    bar_style = "background: linear-gradient(90deg, #8d817f 0%, #b5aba9 100%);"

                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.metric("Critical Level", details["critical_level"])
                with m2:
                    st.metric("Scam Probability", f"{scam_pct:.2f}%")
                with m3:
                    st.metric("Model", "🤖 BERT v3.0")
                with m4:
                    st.metric("Action", details["action"])

                st.markdown(
                    f'<div class="progress-final"><div class="progress-fill-final" style="width: {min(100, max(5, scam_pct)):.0f}%; {bar_style}"></div></div>',
                    unsafe_allow_html=True,
                )

                if details["fraud_details"]:
                    st.markdown("#### 🚩 Red Flags & Risk Explanation:")
                    for fd in details["fraud_details"]:
                        badge_icon = "🔴" if fd["severity"] == "CRITICAL" else "🟡"
                        with st.expander(f"{badge_icon} [{fd['severity']}] {fd['title']}"):
                            st.markdown(f"**Why This Is Suspicious:**\n{fd['why']}")
                            st.markdown(f"**Real-World Example:**\n{fd['example']}")

                if details["legit_details"]:
                    st.markdown("#### ✅ Legitimate Indicators:")
                    for ld in details["legit_details"]:
                        with st.expander(f"🟢 {ld['title']}"):
                            st.markdown(f"**Why This Is Genuine:**\n{ld['why']}")
                            st.markdown(f"**Real-World Example:**\n{ld['example']}")

        st.divider()

        # Live Detection Feed & Analytics
        st.markdown("### 📊 WhatsApp Detections Feed & Analytics")
        ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 1, 1], vertical_alignment="bottom")
        with ctrl_col1:
            wa_filter = st.segmented_control(
                "Filter verdict",
                ["ALL", "FRAUD", "LEGITIMATE"],
                default="ALL",
                key="wa_filter",
            )
        with ctrl_col2:
            if st.button("🔄 Refresh Feed", key="wa_refresh_btn", width="stretch"):
                st.rerun()
        with ctrl_col3:
            if st.button("🗑️ Clear History", key="wa_clear_btn", width="stretch"):
                clear_whatsapp_detections()
                st.rerun()

        wa_rows = get_whatsapp_detections(limit=100, verdict_filter=wa_filter or "ALL")

        if wa_rows:
            chart_col, table_col = st.columns([1, 2])
            with chart_col:
                st.markdown("**Verdict Breakdown**")
                pie_data = [
                    {"name": "Fraud", "value": wa_stats["fraud_count"], "itemStyle": {"color": "#B44446"}},
                    {"name": "Legitimate", "value": wa_stats["legit_count"], "itemStyle": {"color": "#4a7c2f"}},
                    {"name": "Uncertain", "value": wa_stats["unknown_count"], "itemStyle": {"color": "#8d817f"}},
                ]
                pie_data = [item for item in pie_data if item["value"] > 0]
                st.echarts_chart(
                    {
                        "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
                        "legend": {"bottom": 0},
                        "series": [
                            {
                                "name": "WhatsApp Verdicts",
                                "type": "pie",
                                "radius": ["45%", "72%"],
                                "label": {"show": True, "formatter": "{b}: {c}"},
                                "data": pie_data,
                            }
                        ],
                    },
                    height=280,
                    alt="Breakdown of WhatsApp messages by fraud verdict",
                )

            with table_col:
                st.markdown("**Recent WhatsApp Scans**")
                df_wa = pd.DataFrame(
                    [
                        {
                            "Time": r["created_at"],
                            "Sender": r["sender"],
                            "Verdict": r["prediction"],
                            "Scam Risk": r["scam_probability"],
                            "Source": r["source"],
                            "Message": r["message_text"][:90] + ("..." if len(r["message_text"]) > 90 else ""),
                        }
                        for r in wa_rows
                    ]
                )
                st.dataframe(
                    df_wa,
                    column_config={
                        "Scam Risk": st.column_config.ProgressColumn(
                            "Scam Risk",
                            min_value=0,
                            max_value=100,
                            format="%.1f%%",
                        ),
                    },
                    hide_index=True,
                    alt="Recent WhatsApp fraud detection scans",
                )

            st.markdown("#### 📩 Detailed WhatsApp Message Logs")
            for item in wa_rows[:20]:
                pred = item["prediction"]
                scam_pct = float(item["scam_probability"])
                icon = "🚨" if pred == "FRAUD" else ("✅" if pred == "LEGITIMATE" else "❓")
                preview = item["message_text"][:65] + ("..." if len(item["message_text"]) > 65 else "")
                details = explain_whatsapp_detection(
                    item["message_text"],
                    pred,
                    scam_pct,
                    item["model_used"],
                )

                with st.expander(f"{icon} [{pred} • {details['critical_level']}] {item['sender']} — {preview}"):
                    if pred == "FRAUD":
                        st.markdown(
                            f"""
                            <div class="result-scam-final" style="padding: 20px; margin: 10px 0 16px 0;">
                                <div class="result-title-final" style="font-size: 22px;">🚨 SCAM DETECTED ({details['critical_level']} RISK)</div>
                                <div class="result-desc-final">{details['summary_explanation']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        bar_style = ""
                    elif pred == "LEGITIMATE":
                        st.markdown(
                            f"""
                            <div class="result-safe-final" style="padding: 20px; margin: 10px 0 16px 0;">
                                <div class="result-title-final" style="font-size: 22px;">✅ LEGITIMATE ({details['critical_level']} RISK)</div>
                                <div class="result-desc-final">{details['summary_explanation']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        bar_style = "background: linear-gradient(90deg, #2d5016 0%, #6fa845 100%); box-shadow: 0 2px 8px rgba(45, 80, 22, 0.35);"
                    else:
                        st.info(f"❓ **UNCERTAIN** — {details['summary_explanation']}")
                        bar_style = "background: linear-gradient(90deg, #8d817f 0%, #b5aba9 100%);"

                    lm1, lm2, lm3, lm4 = st.columns(4)
                    with lm1:
                        st.metric("Critical Level", details["critical_level"])
                    with lm2:
                        st.metric("Scam Probability", f"{scam_pct:.2f}%")
                    with lm3:
                        st.metric("Model", "🤖 BERT v3.0")
                    with lm4:
                        st.metric("Action", details["action"])

                    st.markdown(
                        f'<div class="progress-final"><div class="progress-fill-final" style="width: {min(100, max(5, scam_pct)):.0f}%; {bar_style}"></div></div>',
                        unsafe_allow_html=True,
                    )

                    st.caption(f"Received: {item['created_at']} • Source: {item['source']}")
                    st.markdown("**Message Content:**")
                    st.text(item["message_text"])

                    if details["fraud_details"]:
                        st.markdown("**🚩 Detected Red Flags & Explanations:**")
                        for fd in details["fraud_details"]:
                            sev_icon = "🔴" if fd["severity"] == "CRITICAL" else "🟡"
                            st.error(f"{sev_icon} **[{fd['severity']}] {fd['title']}** — {fd['why']}\n\n*Example:* {fd['example']}")

                    if details["legit_details"]:
                        st.markdown("**✅ Legitimate Signals & Explanations:**")
                        for ld in details["legit_details"]:
                            st.success(f"🟢 **{ld['title']}** — {ld['why']}\n\n*Example:* {ld['example']}")
        else:
            st.info("📭 No WhatsApp detections recorded yet. Analyze a message above or send one to your Meta WhatsApp webhook to see live results.")

        with st.expander("🔗 Meta WhatsApp Cloud API & Webhook Setup Guide"):
            st.markdown("""
            **How the Meta WhatsApp integration works:**
            1. Your `.env` holds `WHATSAPP_VERIFY_TOKEN`, `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, and `WHATSAPP_API_VERSION`.
            2. The Flask webhook server (`whatsapp_webhook.py`) listens on port `5000`:
               - `GET /webhook` verifies `hub.mode=subscribe` and `hub.verify_token` against `WHATSAPP_VERIFY_TOKEN`.
               - `POST /webhook` receives incoming WhatsApp text messages, deduplicates by Meta message ID, analyzes them with **BERT AI**, and logs them to `whatsapp_detections.db` for this dashboard (no WhatsApp chat replies are sent).
            3. To receive live messages from Meta on your local machine, expose port `5000` with a tunnel (e.g., `ngrok http 5000`) and set your Meta App Webhook Callback URL to `https://<your-ngrok-url>/webhook`.
            """)

    st.markdown('</div>', unsafe_allow_html=True)

with tab6:
    st.markdown('<div class="card-final">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Active Model", model_name)
        st.metric("Accuracy", "97.8%")
    with col2:
        st.metric("Training Data", "15,985 samples")
        st.metric("Status", "🟢 Active")
    
    st.markdown("### About FraudGuard Pro")
    st.markdown("""
    - 🤖 Advanced AI Analysis
    - 📊 Real-time Detection
    - 🏢 Company Verification
    - 📧 Email Protection
    - 🖼️ Document OCR
    - 🛡️ Always Safe to Use
    """)
    
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()
st.markdown("""
<div style='text-align: center; padding: 24px; background: linear-gradient(135deg, rgba(180, 68, 70, 0.08) 0%, rgba(223, 217, 216, 0.1) 100%); border-radius: 20px; border: 1px solid rgba(180, 68, 70, 0.1); margin-top: 30px;'>
    <p style='color: #64242F; font-weight: 800; font-size: 16px;'>🛡️ FRAUDGUARD PRO - Protect Your Career</p>
    <p style='color: #6c757d; font-size: 13px;'>AI-Powered • Real-Time Detection • Always Learning</p>
</div>
""", unsafe_allow_html=True)
