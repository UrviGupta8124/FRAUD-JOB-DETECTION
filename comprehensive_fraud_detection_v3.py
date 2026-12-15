"""
🛡️ COMPREHENSIVE JOB FRAUD DETECTION SYSTEM v3.0
Research-Based with Detailed Explanations
"""

import re
from typing import Dict

def analyze_message_comprehensively(text: str) -> Dict:
    """
    Comprehensive fraud detection with detailed reasons
    """
    
    text_lower = text.lower()
    
    # Detailed fraud indicators with REASONS
    critical_fraud_keywords = {
        'otp': {
            'keywords': ['otp', 'one time password', 'verification code'],
            'why': 'No legitimate employer needs your OTP. This is used for identity theft and accessing your bank accounts.',
            'example': 'Scammers use OTPs to log into your banking apps and steal money.'
        },
        'bank_details': {
            'keywords': ['bank account number', 'account details', 'ifsc code', 'routing number'],
            'why': 'Banks, employers, and governments NEVER ask for account numbers before employment. This is classic identity theft.',
            'example': 'Stolen bank details are used to fraudulently apply for loans in your name.'
        },
        'cvv_pin': {
            'keywords': ['cvv', 'card verification', 'security code', 'pin number', 'atm pin'],
            'why': 'No one should ever ask for CVV or PIN. These are equivalent to asking for your password - never share them.',
            'example': 'Scammers use CVV to make fraudulent charges on stolen cards immediately.'
        },
        'passwords': {
            'keywords': ['password required', 'net banking password', 'login credentials', 'access code'],
            'why': 'No company needs your passwords. This is direct account takeover attempt.',
            'example': 'With your credentials, scammers empty bank accounts or commit crimes in your name.'
        },
        'payment_requests': {
            'keywords': ['send money', 'transfer funds', 'wire transfer', 'pay upfront', 'submit payment'],
            'why': 'Legitimate employers NEVER ask candidates to pay. All hiring costs are covered by the company. FTC data shows this is in 80% of scam cases.',
            'example': 'Scammers ask for "processing fee" then disappear with the money.'
        },
        'upi_payment': {
            'keywords': ['send via upi', 'google pay:', 'phonpe:', 'paytm:', 'personal mobile number'],
            'why': 'Personal payment methods are used to hide the scammer\'s identity. Real companies use business banking accounts.',
            'example': 'Money sent to personal UPI IDs disappears into scammer\'s account with no company record.'
        },
        'fees': {
            'keywords': ['registration fee', 'processing fee', 'training fee', 'verification fee', 'admin fee', 'security deposit'],
            'why': 'Background checks, training, and verification are ALWAYS paid by the employer. Any fee request is a scam.',
            'example': 'FTC reports victims paid anywhere from ₹2,500 to ₹25,000 in fake "fees" before realizing it was fraud.'
        },
    }
    
    # Detailed legitimate indicators with REASONS
    legitimate_keywords = {
        'interview_process': {
            'keywords': ['interview scheduled', 'technical interview', 'hr interview', 'interview round', 'skill assessment'],
            'why': 'Every legitimate job has interviews to assess your skills and fit. This is standard industry practice.',
            'example': 'Real companies: Phone screen → Technical interview → HR interview → Offer'
        },
        'formal_process': {
            'keywords': ['application received', 'application under review', 'shortlisted', 'offer letter', 'appointment letter'],
            'why': 'Formal documentation proves the company is tracking your application professionally.',
            'example': 'You receive official email: "Application Status: Shortlisted for Interview Round 1"'
        },
        'official_contact': {
            'keywords': ['official company email', 'careers@', 'hr@', '@company.com', 'office address', 'phone number'],
            'why': 'Official email addresses and phone numbers are verifiable. If you can verify the company independently, it\'s legitimate.',
            'example': 'careers@microsoft.com is verifiable. yourscammer@gmail.com is not.'
        },
        'salary_details': {
            'keywords': ['monthly salary', 'annual package', 'ctc', 'salary structure', 'health insurance', 'paid leave'],
            'why': 'Real jobs clearly specify compensation because it\'s a legal employment contract.',
            'example': 'Offer specifies: ₹60,000/month + ₹75,000 annual bonus + Health insurance'
        },
        'employment_terms': {
            'keywords': ['probation period', 'notice period', 'joining date', 'employment contract', 'job title'],
            'why': 'Legal contracts with clear terms protect both you and the employer. Scammers don\'t provide these.',
            'example': 'Contract states: "Probation 6 months, Notice period 30 days, Start Jan 1, 2025"'
        },
        'no_fees': {
            'keywords': ['no registration fee', 'no payment needed', 'no upfront cost', 'company covers all'],
            'why': 'Real companies explicitly state no fees because they know scammers ask for money.',
            'example': '"No registration fees or security deposits required. All costs covered by us."'
        },
    }
    
    result = {
        'critical_fraud_flags': [],
        'legitimate_flags': [],
        'detailed_analysis': [],
        'fraud_score': 0.0,
        'legitimate_score': 0.0,
        'prediction': None,
        'confidence': 0.0,
    }
    
    # Negation detection - improved to handle "no X or Y" patterns
    negations = ['no ', 'not ', 'never ', 'without ', 'no need', 'not required']
    
    # Check CRITICAL FRAUD
    for category, data in critical_fraud_keywords.items():
        for keyword in data['keywords']:
            if keyword in text_lower:
                # Check if negated - look in a wider context window
                is_negated = False
                
                # Method 1: Direct negation check (e.g., "no registration fee")
                is_negated = any(f"{neg}{keyword}" in text_lower for neg in negations)
                
                # Method 2: Look for negation in surrounding sentences
                if not is_negated:
                    # Find the sentence containing the keyword
                    sentences = text_lower.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            # Check if sentence starts with or contains negation
                            sentence_stripped = sentence.strip()
                            if any(sentence_stripped.startswith(neg.strip()) for neg in negations):
                                is_negated = True
                            # Check for "or" pattern like "no X or Y"
                            if 'no ' in sentence and ' or ' in sentence:
                                # Check if negation comes before the keyword
                                no_index = sentence.find('no ')
                                keyword_index = sentence.find(keyword)
                                if no_index < keyword_index:
                                    is_negated = True
                
                if not is_negated:
                    result['critical_fraud_flags'].append({
                        'keyword': keyword,
                        'category': category,
                        'why_suspicious': data['why'],
                        'real_world_example': data['example']
                    })
                    result['fraud_score'] += 0.95
                    result['detailed_analysis'].append({
                        'type': 'CRITICAL_FRAUD',
                        'keyword': keyword,
                        'reason': data['why'],
                        'example': data['example']
                    })
    
    # If critical fraud found, return immediately
    if result['critical_fraud_flags']:
        result['prediction'] = 'FRAUD'
        result['confidence'] = min(0.99, result['fraud_score'] / (len(result['critical_fraud_flags']) * 0.95) * 0.99)
        return result
    
    # Check LEGITIMATE
    for category, data in legitimate_keywords.items():
        for keyword in data['keywords']:
            if keyword in text_lower:
                result['legitimate_flags'].append({
                    'keyword': keyword,
                    'category': category,
                    'why_genuine': data['why'],
                    'real_world_example': data['example']
                })
                result['legitimate_score'] += 0.90
                result['detailed_analysis'].append({
                    'type': 'LEGITIMATE',
                    'keyword': keyword,
                    'reason': data['why'],
                    'example': data['example']
                })
    
    # Decision
    if result['legitimate_score'] >= 0.90:  # 1 or more legitimate signals
        result['prediction'] = 'LEGITIMATE'
        result['confidence'] = min(0.99, 0.75 + (result['legitimate_score'] / 10))
    elif result['fraud_score'] >= 0.95:  # any fraud signal
        result['prediction'] = 'FRAUD'
        result['confidence'] = min(0.99, result['fraud_score'] / 3)
    else:
        result['prediction'] = 'UNKNOWN'
        result['confidence'] = 0.5
    
    return result


# TEST
if __name__ == "__main__":
    test_messages = [
        "Send ₹5000 registration fee via UPI. We need your OTP and bank account number.",
        "Interview scheduled for 15 Dec 2024. Contact: careers@company.com",
    ]
    
    for msg in test_messages:
        result = analyze_message_comprehensively(msg)
        print(f"\n{'='*80}")
        print(f"Prediction: {result['prediction']} ({result['confidence']:.1%})")
        print(f"Text: {msg[:60]}...")
        print(f"\nDetailed Analysis:")
        for analysis in result['detailed_analysis']:
            print(f"  🔍 {analysis['type']}: {analysis['keyword']}")
            print(f"     Why: {analysis['reason']}")
            print(f"     Example: {analysis['example']}")
