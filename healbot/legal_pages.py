"""
Legal pages for HealBot - Terms of Service and Privacy Policy.
"""

import streamlit as st
from healbot.ui_components import show_page_header


def terms_of_service_page():
    """Display the Terms of Service page."""
    show_page_header("Terms of Service", show_disclaimer=False)

    st.markdown("""
## Terms of Service

**Last Updated: February 2024**

### 1. Acceptance of Terms

By accessing or using HealBot ("the Service"), you agree to be bound by these Terms of Service.
If you do not agree to these terms, please do not use the Service.

### 2. Description of Service

HealBot is an AI-powered rehabilitation assistant that provides informational guidance for
post-surgical recovery. The Service generates personalized exercise recommendations and
motivational support based on user-provided information.

### 3. Medical Disclaimer

**THE SERVICE IS NOT A SUBSTITUTE FOR PROFESSIONAL MEDICAL ADVICE, DIAGNOSIS, OR TREATMENT.**

- The information provided by HealBot is for general informational purposes only
- Always consult with your physician, physiotherapist, or qualified healthcare provider
  before starting any exercise program
- Never disregard professional medical advice or delay seeking it because of information
  from this Service
- If you experience pain, discomfort, or any concerning symptoms, stop immediately and
  consult a healthcare professional

### 4. User Responsibilities

By using the Service, you agree to:

- Provide accurate information about your medical condition and surgery
- Consult with your healthcare provider before following any recommendations
- Report any adverse effects or concerns to your healthcare provider immediately
- Not rely solely on this Service for your rehabilitation

### 5. Limitation of Liability

TO THE MAXIMUM EXTENT PERMITTED BY LAW:

- The Service is provided "as is" without warranties of any kind
- We are not liable for any injuries, damages, or losses resulting from use of the Service
- We do not guarantee the accuracy, completeness, or usefulness of any information provided
- Your use of the Service is at your own risk

### 6. Data Collection and Privacy

Your use of the Service is also governed by our Privacy Policy. By using the Service,
you consent to the collection and use of information as described in our Privacy Policy.

### 7. Modifications

We reserve the right to modify these Terms at any time. Continued use of the Service
after modifications constitutes acceptance of the updated Terms.

### 8. Termination

We may terminate or suspend access to the Service at any time, without prior notice,
for any reason.

### 9. Contact

For questions about these Terms, please contact us at [support email].

---

*By using HealBot, you acknowledge that you have read, understood, and agree to be bound
by these Terms of Service.*
    """)

    if st.button("Back to App"):
        st.session_state.page = "surgery_info"
        st.rerun()


def privacy_policy_page():
    """Display the Privacy Policy page."""
    show_page_header("Privacy Policy", show_disclaimer=False)

    st.markdown("""
## Privacy Policy

**Last Updated: February 2024**

### 1. Introduction

This Privacy Policy explains how HealBot ("we", "us", or "our") collects, uses, and
protects your personal information when you use our AI-powered rehabilitation assistant.

### 2. Information We Collect

#### 2.1 Information You Provide

- **Surgery Information**: Type of surgery, surgery name, surgery date
- **Health Metrics**: Pain levels, mental wellness scores, physical wellness scores
- **Activity Data**: Steps taken, calories burned, sleep duration (when provided)
- **Feedback**: Your ratings and comments about exercises and recovery progress

#### 2.2 Automatically Collected Information

- Session data for app functionality
- Usage patterns within the application

### 3. How We Use Your Information

We use your information to:

- Generate personalized rehabilitation plans
- Track your recovery progress over time
- Improve the quality of our recommendations
- Provide motivational support tailored to your situation

### 4. Data Storage and Security

- Your data is stored locally on your device/session
- We implement reasonable security measures to protect your information
- No data is currently shared with third parties except for AI processing

### 5. Third-Party Services

We use Relevance.ai for AI-powered plan generation. Information sent to this service
includes your surgery details and health metrics to generate personalized recommendations.

### 6. Data Retention

- Session data is retained only for the duration of your active session
- Database records are retained until you request deletion
- You may request deletion of your data at any time

### 7. Your Rights

You have the right to:

- **Access**: Request a copy of your personal data
- **Correction**: Request correction of inaccurate data
- **Deletion**: Request deletion of your personal data
- **Portability**: Request your data in a portable format
- **Withdraw Consent**: Stop using the service at any time

### 8. Children's Privacy

This Service is not intended for individuals under 18 years of age.
We do not knowingly collect information from children.

### 9. Changes to This Policy

We may update this Privacy Policy periodically. We will notify you of any
material changes by posting the new policy on this page.

### 10. Health Information Notice

**IMPORTANT**: The health information you provide is sensitive data.
While we take measures to protect this information:

- We recommend not entering highly sensitive personal identifiers
- Consider the information you share carefully
- This application is designed for personal use in consultation with healthcare providers

### 11. Contact Us

For privacy-related questions or to exercise your data rights, please contact us at [support email].

---

*By using HealBot, you acknowledge that you have read and understood this Privacy Policy
and consent to the collection and use of your information as described.*
    """)

    if st.button("Back to App"):
        st.session_state.page = "surgery_info"
        st.rerun()
