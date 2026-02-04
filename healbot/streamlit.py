import streamlit as st
import random
import json

from healbot.llm_text_generation import generate_recovery_plan_info, ModelPayload
from healbot.data_models import PatientBiomarkers, PatientCheckup, PreviousDayFeedback
from healbot.database import (
    create_connection,
    create_table,
    enter_data_into_database,
    retrieve_most_recent_data,
)
from healbot.config import get_config
from healbot.ui_components import show_medical_disclaimer, show_footer, show_page_header
from healbot.legal_pages import terms_of_service_page, privacy_policy_page
from healbot.auth import (
    create_users_table,
    login_page,
    is_authenticated,
    get_current_user,
    logout,
    get_user_consent,
    update_consent,
)


def get_db_connection():
    """Get or create database connection."""
    config = get_config()
    conn = create_connection(config.database_path)
    create_table(conn)
    create_users_table(conn)
    return conn


def consent_page(conn):
    """Display the consent collection page."""
    show_page_header("Terms and Consent", show_disclaimer=False)

    st.markdown("""
    ## Before You Begin

    Please review and accept our Terms of Service and Privacy Policy to continue using HealBot.
    """)

    st.markdown("### Terms of Service")
    with st.expander("View Terms of Service"):
        st.markdown("""
        By using HealBot, you acknowledge that:
        - This is an AI-powered tool for informational purposes only
        - It is NOT a substitute for professional medical advice
        - You will consult your healthcare provider before following any recommendations
        - You use this service at your own risk

        [Read full Terms of Service](?page=terms)
        """)

    terms_accepted = st.checkbox("I have read and agree to the Terms of Service")

    st.markdown("### Privacy Policy")
    with st.expander("View Privacy Policy Summary"):
        st.markdown("""
        We collect:
        - Surgery and health information you provide
        - Daily wellness metrics and feedback

        We use this data to:
        - Generate personalized rehabilitation plans
        - Track your recovery progress

        [Read full Privacy Policy](?page=privacy)
        """)

    privacy_accepted = st.checkbox("I have read and agree to the Privacy Policy")

    st.markdown("### Medical Acknowledgment")
    medical_ack = st.checkbox(
        "I understand that HealBot provides AI-generated guidance and is NOT a substitute "
        "for professional medical advice. I will consult my healthcare provider before "
        "following any exercise recommendations."
    )

    if st.button("Continue", disabled=not (terms_accepted and privacy_accepted and medical_ack)):
        user = get_current_user()
        if user:
            update_consent(conn, user.user_id, terms_accepted, privacy_accepted)
            st.session_state.page = "surgery_info"
            st.rerun()


# Function to load the main interface
def load_interface():
    show_page_header("Your Recovery Plan")

    previous_day_activity_steps = random.randint(2000, 10000)
    previous_day_activity_energy_burned = round(random.uniform(1800, 3500), 1)
    sleep_in_bed_duration = round(random.uniform(6.0, 9.0), 1)

    bod_checkup = PatientCheckup(
        current_mental_wellness=st.session_state.current_mental_wellness,
        current_physical_wellness=st.session_state.current_physical_wellness,
        current_pain_level=st.session_state.current_pain_level,
    )

    biomarkers = PatientBiomarkers(
        previous_day_activity_steps=previous_day_activity_steps,
        previous_day_activity_energy_burned=previous_day_activity_energy_burned,
        sleep_in_bed_duration=sleep_in_bed_duration,
    )

    previous_day_feedback = PreviousDayFeedback(
        previous_day_exercise_rating=st.session_state.previous_day_exercise_rating,
        previous_day_exercises=st.session_state.previous_day_exercises,
    )

    pload = ModelPayload(
        surgery_type=st.session_state.surgery_type,
        surgery_name=st.session_state.surgery_name,
        surgery_date=st.session_state.surgery_date,
        days_since_surgery=st.session_state.day_count,
        biomarkers=biomarkers.model_dump(),
        bod_checkup=bod_checkup.model_dump(),
        previous_day_feedback=previous_day_feedback.model_dump(),
    )

    if st.session_state.generate_new_data:
        st.session_state.generate_new_data = False
        if not st.session_state.interface_loaded:
            config = get_config()
            recovery_plan = generate_recovery_plan_info(pload.model_dump(), config.relevance_agent_id)
            st.session_state.interface_loaded = True
        else:
            recovery_plan = {}
    else:
        recovery_plan = {}

    rehab_plan_message = recovery_plan.get("rehab-plan-message")
    rehab_plan_exercises = recovery_plan.get("rehab-plan-exercise")
    rehab_advice = recovery_plan.get("rehab-advice")
    motivation_quote = recovery_plan.get("motivational-quote")

    # Remember exercises for next day
    if rehab_plan_exercises is not None and len(rehab_plan_exercises) > 0:
        st.session_state.previous_day_exercises = rehab_plan_exercises

    col1, col2, col3 = st.columns([1, 2, 1])

    # Column 1 for fitness data
    with col1:
        st.header("🏃Fitness Data")
        st.metric(label="👟 Steps taken", value=f"{previous_day_activity_steps} steps")
        st.metric(label="🌙 Sleep duration", value=f"{sleep_in_bed_duration} hours")
        st.metric(
            label="🔥 Calories burned",
            value=f"{previous_day_activity_energy_burned} calories",
        )

    rehab_plan_exercises_str = ""

    if recovery_plan:
        for exercise, items in rehab_plan_exercises.items():
            rehab_plan_exercises_str += f"""
    **{exercise}**:
    - {items['reason']}
    - {items['description']}
    - number of sets: {items['number of sets']}
    - number of reps: {items['number of reps']}
    """

    # Column 2 for injury rehab plan
    with col2:
        st.header("🩹Injury Rehab Plan")
        st.write(f"Day #{st.session_state.day_count} since surgery")
        st.write(rehab_plan_message)
        st.write(rehab_plan_exercises_str)
        st.write(rehab_advice)

    # Column 3 for motivational quotes
    with col3:
        st.header("💪Motivation for the Day")
        st.write(motivation_quote)

    # Add "End Day" button at the bottom
    if st.button("End Day"):
        st.session_state.page = "feedback"
        st.session_state.interface_loaded = (
            False  # Reset flag when navigating to feedback
        )
        st.rerun()


# Function to load the feedback page
def feedback_page():
    show_page_header("Daily Checkup")
    st.subheader("Good Morning! Let's start your day with a checkup.")

    st.subheader("How are you feeling today?")
    current_mental_wellness = st.slider("Current Mental Wellness", 1, 10, 5)
    current_physical_wellness = st.slider("Current Physical Wellness", 1, 10, 5)
    current_pain_level = st.slider("Current Pain Level", 1, 10, 5)
    other_feedback_patient = st.text_area("Other Feedback for Patient Checkup:")

    st.subheader("How did you feel yesterday during the exercises?")
    previous_day_exercise_rating = st.slider("Previous Day Exercise Rating", 1, 10, 5)
    other_feedback_previous_day = st.text_area("Other Feedback for Yesterday:")

    if st.button("Submit Feedback"):
        st.session_state.current_mental_wellness = current_mental_wellness
        st.session_state.current_physical_wellness = current_physical_wellness
        st.session_state.current_pain_level = current_pain_level
        st.session_state.other_feedback_patient = other_feedback_patient

        st.session_state.previous_day_exercise_rating = previous_day_exercise_rating
        st.session_state.other_feedback_previous_day = other_feedback_previous_day

        st.session_state.day_count += 1
        st.session_state.page = "main"
        st.success("Thank you for your feedback! Recovery plan will be generated.")
        st.rerun()


def surgery_info_page():
    show_page_header("Surgery Information")
    st.subheader("Enter Your Surgery Details")

    # flag for generating a new recovery plan
    st.session_state.generate_new_data = False

    st.session_state.current_mental_wellness = None
    st.session_state.current_physical_wellness = None
    st.session_state.current_pain_level = None
    st.session_state.other_feedback_patient = None

    st.session_state.previous_day_exercise_rating = None
    st.session_state.other_feedback_previous_day = None

    if "previous_day_exercises" not in st.session_state:
        st.session_state.previous_day_exercises = {}

    surgery_type = st.text_input("Surgery Type", "Knee Surgery")
    surgery_name = st.text_input(
        "Surgery Name", "ACL Reconstruction and Meniscus Repair"
    )
    surgery_date = st.text_input("Surgery Date", "2024-06-08")

    st.session_state.day_count = 1
    # Use authenticated user's ID instead of hardcoded ID
    user = get_current_user()
    if user:
        st.session_state.patient_id = user.user_id

    if st.button("Submit Surgery Info"):
        st.session_state.surgery_type = surgery_type
        st.session_state.surgery_name = surgery_name
        st.session_state.surgery_date = surgery_date

        st.session_state.page = "main"
        st.rerun()


if __name__ == "__main__":
    # Configure page
    st.set_page_config(
        page_title="HealBot - AI Rehabilitation Assistant",
        page_icon="🏥",
        layout="wide"
    )

    # Initialize database connection
    conn = get_db_connection()

    # Initialize session state
    if "page" not in st.session_state:
        st.session_state.page = "login"

    if "day_count" not in st.session_state:
        st.session_state.day_count = 1

    if "interface_loaded" not in st.session_state:
        st.session_state.interface_loaded = False

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    # Check for URL query parameters for legal pages
    query_params = st.query_params
    if query_params.get("page") == "terms":
        st.session_state.page = "terms"
    elif query_params.get("page") == "privacy":
        st.session_state.page = "privacy"

    # Show logout button in sidebar if authenticated
    if is_authenticated():
        user = get_current_user()
        with st.sidebar:
            st.write(f"Logged in as: {user.email}")
            if st.button("Logout"):
                logout()
                st.rerun()

    # Public pages (no auth required)
    if st.session_state.page == "terms":
        terms_of_service_page()
    elif st.session_state.page == "privacy":
        privacy_policy_page()
    elif st.session_state.page == "login":
        login_page(conn)
    # Protected pages (auth required)
    elif not is_authenticated():
        st.session_state.page = "login"
        st.rerun()
    else:
        # Check if user has accepted terms
        user = get_current_user()
        terms_ok, privacy_ok = get_user_consent(conn, user.user_id)

        if not (terms_ok and privacy_ok) and st.session_state.page != "consent":
            st.session_state.page = "consent"
            st.rerun()

        if st.session_state.page == "consent":
            consent_page(conn)
        elif st.session_state.page == "surgery_info":
            surgery_info_page()
        elif st.session_state.page == "main":
            st.session_state.generate_new_data = True
            load_interface()
        elif st.session_state.page == "feedback":
            feedback_page()

    # Show footer on all pages
    show_footer()
