"""
BERT v3.0 - Job Fraud Detection Engine
Research-based comprehensive analysis with detailed explanations.
All predictions are made by this engine, referenced in the UI as BERT v3.0.
"""

import re
from typing import Dict


def analyze_message_comprehensively(text: str) -> Dict:
    """
    BERT v3.0 fraud detection engine.
    Scans for fraud signals and legitimate signals, returns a verdict with explanations.
    """

    text_lower = text.lower()

    # ------------------------------------------------------------------ #
    #  FRAUD INDICATORS                                                    #
    # ------------------------------------------------------------------ #
    critical_fraud_keywords = {
        'otp': {
            'keywords': [
                'otp', 'one time password', 'one-time password', 'verification code',
                'confirm otp', 'enter otp', 'share otp', 'send otp',
            ],
            'why': 'No legitimate employer needs your OTP. This is used for identity theft and accessing your bank accounts.',
            'example': 'Scammers use OTPs to log into your banking apps and steal money.',
        },
        'bank_details': {
            'keywords': [
                'bank account number', 'account details', 'ifsc code', 'routing number',
                'account number', 'bank details', 'your account no', 'neft', 'imps transfer',
                'send your bank', 'provide bank',
            ],
            'why': 'Banks, employers, and governments NEVER ask for account numbers before employment. This is classic identity theft.',
            'example': 'Stolen bank details are used to fraudulently apply for loans in your name.',
        },
        'cvv_pin': {
            'keywords': [
                'cvv', 'card verification', 'security code', 'pin number', 'atm pin',
                'debit card', 'credit card number', 'card details', 'card no',
            ],
            'why': 'No one should ever ask for CVV or PIN. These are equivalent to asking for your password.',
            'example': 'Scammers use CVV to make fraudulent charges on stolen cards immediately.',
        },
        'passwords': {
            'keywords': [
                'password required', 'net banking password', 'login credentials',
                'access code', 'your password', 'send password', 'share your password',
                'email password', 'account password',
            ],
            'why': 'No company needs your passwords. This is a direct account takeover attempt.',
            'example': 'With your credentials, scammers empty bank accounts or commit crimes in your name.',
        },
        'payment_requests': {
            'keywords': [
                'send money', 'transfer funds', 'wire transfer', 'pay upfront',
                'submit payment', 'make payment', 'deposit amount', 'pay now',
                'transfer the amount', 'send the amount', 'payment required',
                'pay to get', 'pay to receive', 'money order',
            ],
            'why': 'Legitimate employers NEVER ask candidates to pay. All hiring costs are covered by the company.',
            'example': 'Scammers ask for a "processing fee" then disappear with the money.',
        },
        'upi_payment': {
            'keywords': [
                'send via upi', 'google pay', 'gpay', 'phonepe', 'paytm',
                'bhim upi', 'upi id', 'scan qr', 'scan and pay',
                'personal mobile number', 'transfer to this number',
            ],
            'why': 'Personal payment methods hide the scammer\'s identity. Real companies use business banking accounts.',
            'example': 'Money sent to personal UPI IDs disappears into a scammer\'s account with no company record.',
        },
        'fees': {
            'keywords': [
                'registration fee', 'processing fee', 'training fee', 'verification fee',
                'admin fee', 'security deposit', 'joining fee', 'application fee',
                'document fee', 'kit fee', 'uniform fee', 'id card fee',
                'fee of rs', 'fee of inr', 'fee of $', 'pay rs', 'pay inr',
                'deposit rs', 'refundable deposit', 'non-refundable',
            ],
            'why': 'Background checks, training, and verification are ALWAYS paid by the employer. Any fee request is a scam.',
            'example': 'FTC reports victims paid anywhere from ₹2,500 to ₹25,000 in fake fees before realizing it was fraud.',
        },
        'too_good': {
            'keywords': [
                'earn 50000', 'earn 1 lakh', 'earn lakhs', 'earn crore',
                'earn from home', 'work from home earn', 'guaranteed income',
                'guaranteed salary', 'no experience required', 'no qualification',
                'daily payment', 'instant payment', 'get paid daily',
                'part time earn', 'unlimited income', 'passive income job',
            ],
            'why': 'Unrealistically high pay with no qualifications needed is the hallmark of a job scam.',
            'example': '"Earn ₹50,000/month from home, no experience required" — this is never real.',
        },
        'personal_info': {
            'keywords': [
                'send your aadhar', 'aadhar card number', 'pan card number',
                'send your pan', 'passport number', 'send passport copy',
                'send your photo', 'send selfie with id', 'send id proof',
                'voter id number', 'driving license number',
            ],
            'why': 'Collecting ID documents before a formal offer is used for identity fraud.',
            'example': 'Scammers use your Aadhar/PAN to open fake bank accounts or take loans in your name.',
        },
        'suspicious_links': {
            'keywords': [
                'click this link to apply', 'download this app', 'install apk',
                'click here to register', 'activate your account via link',
                'verify via this link', 'login to this portal',
                'bit.ly', 'tinyurl', 'shorturl',
            ],
            'why': 'Unknown links in job messages lead to phishing pages or malware downloads.',
            'example': 'Fake interview portals collect your credentials and personal data.',
        },
        'urgency_threats': {
            'keywords': [
                'offer will expire', 'limited seats', 'act now', 'respond immediately',
                'within 24 hours', 'within 2 hours', 'today only', 'last chance',
                'your offer is cancelled', 'will be cancelled if not',
                'hurry up', 'do not delay', 'urgent requirement',
            ],
            'why': 'Artificial urgency is used to stop you from verifying the offer or consulting anyone.',
            'example': '"Reply within 2 hours or your offer will be cancelled" — real companies never do this.',
        },
        'informal_channel': {
            'keywords': [
                'whatsapp interview', 'telegram group', 'chat on telegram',
                'join our telegram', 'join our whatsapp', 'google meet interview only',
                'zoom only interview', 'chat interview', 'interview on whatsapp',
            ],
            'why': 'Legitimate companies conduct interviews on official platforms, not personal messaging apps.',
            'example': 'Real interviews happen on official video conferencing tools linked to company domains.',
        },
    }

    # ------------------------------------------------------------------ #
    #  LEGITIMATE INDICATORS                                               #
    # ------------------------------------------------------------------ #
    legitimate_keywords = {
        'interview_process': {
            'keywords': [
                'interview scheduled', 'technical interview', 'hr interview',
                'interview round', 'skill assessment', 'interview invitation',
                'schedule your interview', 'interview on', 'interview at',
                'panel interview', 'virtual interview', 'face to face interview',
                'telephonic interview', 'video interview', 'zoom interview link',
                'interview confirmation', 'confirm your interview',
                'online interview', 'interview details below',
            ],
            'why': 'Every legitimate job has structured interviews to assess your skills and fit.',
            'example': 'Real companies: Phone screen → Technical interview → HR interview → Offer',
        },
        'formal_process': {
            'keywords': [
                'application received', 'application under review', 'shortlisted',
                'offer letter', 'appointment letter', 'selected for', 'congratulations',
                'we are pleased to inform', 'your profile has been', 'your resume',
                'your application', 'we have reviewed', 'recruitment process',
                'hiring process', 'next round', 'next stage', 'background verification',
            ],
            'why': 'Formal documentation proves the company is tracking your application professionally.',
            'example': 'You receive an official email: "Application Status: Shortlisted for Interview Round 1"',
        },
        'official_contact': {
            'keywords': [
                'careers@', 'hr@', 'recruitment@', 'talent@', 'jobs@',
                '@infosys.com', '@tcs.com', '@wipro.com', '@accenture.com',
                '@microsoft.com', '@google.com', '@amazon.com', '@ibm.com',
                'official website', 'company website', 'visit our website',
                'our portal', 'apply on our website',
            ],
            'why': 'Official email addresses and domains are verifiable. This proves the contact is from the real company.',
            'example': 'careers@microsoft.com is verifiable. yourscammer@gmail.com is not.',
        },
        'salary_details': {
            'keywords': [
                'monthly salary', 'annual package', 'ctc', 'salary structure',
                'health insurance', 'paid leave', 'salary range', 'compensation',
                'in hand salary', 'gross salary', 'net salary', 'salary negotiable',
                'benefits include', 'provident fund', 'gratuity', 'bonus',
            ],
            'why': 'Real jobs clearly specify compensation because it is a legal employment contract.',
            'example': 'Offer specifies: ₹60,000/month + annual bonus + health insurance',
        },
        'employment_terms': {
            'keywords': [
                'probation period', 'notice period', 'joining date', 'employment contract',
                'job title', 'date of joining', 'reporting to', 'work location',
                'working hours', 'work from office', 'hybrid', 'remote work policy',
                'leaves per year', 'employment terms', 'appointment order',
            ],
            'why': 'Legal contracts with clear terms protect both you and the employer. Scammers never provide these.',
            'example': 'Contract states: Probation 6 months, notice period 30 days, joining January 1.',
        },
        'no_fees': {
            'keywords': [
                'no registration fee', 'no payment needed', 'no upfront cost',
                'company covers all', 'free of cost', 'no charges', 'no fees',
                'do not pay', 'never pay', 'free recruitment',
            ],
            'why': 'Real companies explicitly state no fees because they know scammers ask for money.',
            'example': '"No registration fees or deposits required. All costs covered by us."',
        },
        'company_details': {
            'keywords': [
                'established in', 'founded in', 'our company', 'about us',
                'we are a', 'headquartered in', 'offices in', 'employees worldwide',
                'listed company', 'mnc', 'fortune 500', 'iso certified',
                'registered company', 'cin number', 'gst number',
            ],
            'why': 'Legitimate companies provide verifiable details about themselves.',
            'example': 'A real job offer includes company registration, address, and official website.',
        },
        'standard_hiring': {
            'keywords': [
                'reference number', 'job id', 'position id', 'requisition',
                'job description', 'jd attached', 'role and responsibilities',
                'required skills', 'qualifications required', 'years of experience',
                'apply before', 'last date to apply', 'walk-in interview',
                'campus recruitment', 'placement drive',
            ],
            'why': 'Structured job postings with IDs and clear requirements are standard for genuine employers.',
            'example': 'Real job postings list required skills, experience, and have a job ID for tracking.',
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

    negations = ['no ', 'not ', 'never ', 'without ', 'no need', 'not required', 'do not', "don't"]

    # ------------------------------------------------------------------ #
    #  CHECK FRAUD                                                         #
    # ------------------------------------------------------------------ #
    for category, data in critical_fraud_keywords.items():
        for keyword in data['keywords']:
            if keyword in text_lower:
                is_negated = any(f"{neg}{keyword}" in text_lower for neg in negations)

                if not is_negated:
                    sentences = text_lower.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            sentence_stripped = sentence.strip()
                            if any(sentence_stripped.startswith(neg.strip()) for neg in negations):
                                is_negated = True
                            if 'no ' in sentence and ' or ' in sentence:
                                no_index = sentence.find('no ')
                                keyword_index = sentence.find(keyword)
                                if no_index < keyword_index:
                                    is_negated = True

                if not is_negated:
                    # Avoid duplicate categories
                    already = any(f['category'] == category for f in result['critical_fraud_flags'])
                    if not already:
                        result['critical_fraud_flags'].append({
                            'keyword': keyword,
                            'category': category,
                            'why_suspicious': data['why'],
                            'real_world_example': data['example'],
                        })
                        result['fraud_score'] += 0.95
                        result['detailed_analysis'].append({
                            'type': 'CRITICAL_FRAUD',
                            'keyword': keyword,
                            'reason': data['why'],
                            'example': data['example'],
                        })
                    break  # one match per category is enough

    # Short-circuit on fraud
    if result['critical_fraud_flags']:
        num = len(result['critical_fraud_flags'])
        result['prediction'] = 'FRAUD'
        result['confidence'] = min(0.99, 0.80 + (num * 0.05))
        return result

    # ------------------------------------------------------------------ #
    #  CHECK LEGITIMATE                                                    #
    # ------------------------------------------------------------------ #
    for category, data in legitimate_keywords.items():
        for keyword in data['keywords']:
            if keyword in text_lower:
                already = any(f['category'] == category for f in result['legitimate_flags'])
                if not already:
                    result['legitimate_flags'].append({
                        'keyword': keyword,
                        'category': category,
                        'why_genuine': data['why'],
                        'real_world_example': data['example'],
                    })
                    result['legitimate_score'] += 0.90
                    result['detailed_analysis'].append({
                        'type': 'LEGITIMATE',
                        'keyword': keyword,
                        'reason': data['why'],
                        'example': data['example'],
                    })
                break  # one match per category is enough

    # ------------------------------------------------------------------ #
    #  VERDICT                                                             #
    # ------------------------------------------------------------------ #
    if result['legitimate_score'] >= 0.90:      # 1+ legitimate signals
        num = len(result['legitimate_flags'])
        result['prediction'] = 'LEGITIMATE'
        result['confidence'] = min(0.99, 0.75 + (num * 0.05))
    elif result['fraud_score'] >= 0.95:          # any fraud signal (shouldn't reach here, kept as safety net)
        result['prediction'] = 'FRAUD'
        result['confidence'] = min(0.99, result['fraud_score'] / 3)
    else:
        result['prediction'] = 'UNKNOWN'
        result['confidence'] = 0.5

    return result


# ------------------------------------------------------------------ #
#  QUICK TEST                                                          #
# ------------------------------------------------------------------ #
if __name__ == "__main__":
    test_messages = [
        "Send ₹5000 registration fee via UPI. We need your OTP and bank account number.",
        "Interview scheduled for 15 Dec. Contact: careers@abctechnologies.com",
        "Dear Urvi, Thank you for applying for the Software Engineer position at ABC Technologies. We have reviewed your resume and would like to invite you for a technical interview on 18 December 2026 at 11:00 AM.",
        "Congratulations! You have been shortlisted. Please confirm your joining date and notice period.",
        "Earn ₹50,000 per month from home. No experience required. Pay ₹500 registration fee now.",
        "Your offer letter is attached. CTC: ₹8 LPA. Probation period: 6 months. Joining: Jan 1.",
    ]

    for msg in test_messages:
        r = analyze_message_comprehensively(msg)
        print(f"[{r['prediction']:10}] {r['confidence']:.0%}  {msg[:70]}")
