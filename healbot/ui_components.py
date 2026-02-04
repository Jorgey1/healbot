"""
Reusable UI components for HealBot.
"""

import streamlit as st


MEDICAL_DISCLAIMER = """
**Medical Disclaimer**: This application provides AI-generated rehabilitation guidance for
informational purposes only. It is NOT a substitute for professional medical advice, diagnosis,
or treatment. Always seek the advice of your physician, physiotherapist, or other qualified
health provider with any questions you may have regarding your medical condition or rehabilitation plan.

**Never disregard professional medical advice or delay seeking it because of information provided by this application.**

If you experience severe pain, unusual symptoms, or any emergency, stop exercises immediately
and contact your healthcare provider or emergency services.
"""


def show_medical_disclaimer():
    """Display the medical disclaimer in a warning box."""
    st.warning(MEDICAL_DISCLAIMER, icon="⚠️")


def show_footer():
    """Display footer with links to legal pages."""
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; font-size: 0.8em;">
        <a href="?page=terms">Terms of Service</a> |
        <a href="?page=privacy">Privacy Policy</a> |
        © 2024 HealBot - AI-Assisted Rehabilitation
        </div>
        """,
        unsafe_allow_html=True
    )


def show_page_header(title: str, show_disclaimer: bool = True):
    """
    Display consistent page header with optional disclaimer.

    Args:
        title: The page title to display
        show_disclaimer: Whether to show the medical disclaimer (default True)
    """
    st.title(f"🏥 HealBot - {title}")

    if show_disclaimer:
        with st.expander("⚠️ Important Medical Disclaimer", expanded=False):
            st.markdown(MEDICAL_DISCLAIMER)
