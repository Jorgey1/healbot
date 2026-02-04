import logging
import sqlite3
from typing import Optional

from healbot.data_models import ModelPayload
from healbot.data_models import PatientBiomarkers, PatientCheckup, PreviousDayFeedback

logger = logging.getLogger(__name__)


def create_connection(db_file: str) -> Optional[sqlite3.Connection]:
    """Create connection to SQLite database."""
    try:
        conn = sqlite3.connect(db_file, check_same_thread=False)
        logger.debug("Connection to SQLite DB successful")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        raise


def create_table(conn: sqlite3.Connection) -> None:
    """Create patient_data table if it doesn't exist."""
    create_table_query = """
    CREATE TABLE IF NOT EXISTS patient_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id TEXT NOT NULL,
        surgery_type TEXT,
        surgery_name TEXT,
        surgery_date TEXT,
        days_since_surgery INTEGER,
        previous_day_activity_steps INTEGER,
        previous_day_activity_energy_burned REAL,
        sleep_in_bed_duration REAL,
        current_mental_wellness INTEGER,
        current_physical_wellness INTEGER,
        current_pain_level INTEGER,
        previous_day_exercise_rating INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    try:
        cursor = conn.cursor()
        cursor.execute(create_table_query)
        conn.commit()
        logger.debug("Patient data table created/verified")
    except sqlite3.Error as e:
        logger.error(f"Table creation error: {e}")
        raise


def enter_data_into_database(conn: sqlite3.Connection, patient_id: str, daily_info: ModelPayload) -> None:
    """Insert patient daily data into the database."""
    data = {
        "patient_id": patient_id,
        "surgery_type": daily_info.surgery_type,
        "surgery_name": daily_info.surgery_name,
        "surgery_date": daily_info.surgery_date,
        "days_since_surgery": daily_info.days_since_surgery,
        "previous_day_activity_steps": daily_info.biomarkers.previous_day_activity_steps,
        "previous_day_activity_energy_burned": daily_info.biomarkers.previous_day_activity_energy_burned,
        "sleep_in_bed_duration": daily_info.biomarkers.sleep_in_bed_duration,
        "current_mental_wellness": daily_info.bod_checkup.current_mental_wellness,
        "current_physical_wellness": daily_info.bod_checkup.current_physical_wellness,
        "current_pain_level": daily_info.bod_checkup.current_pain_level,
        "previous_day_exercise_rating": daily_info.previous_day_feedback.previous_day_exercise_rating,
    }

    placeholders = ", ".join("?" * len(data))
    columns = ", ".join(data.keys())
    sql = f"INSERT INTO patient_data ({columns}) VALUES ({placeholders})"

    try:
        cursor = conn.cursor()
        cursor.execute(sql, tuple(data.values()))
        conn.commit()
        logger.debug(f"Data added for patient {patient_id}")
    except sqlite3.Error as e:
        logger.error(f"Data insertion error: {e}")
        raise


def retrieve_most_recent_data(conn, patient_id: str) -> ModelPayload:
    """
    Find entry with highest value of days_since_surgery.

    Uses parameterized queries to prevent SQL injection.
    """

    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM patient_data WHERE patient_id = ? ORDER BY days_since_surgery DESC LIMIT 1",
        (patient_id,)
    )
    row = cursor.fetchone()
    if row is None:
        return None

    biomarkers = PatientBiomarkers(
        previous_day_activity_steps=row[5],
        previous_day_activity_energy_burned=row[6],
        sleep_in_bed_duration=row[7],
    )
    bod_checkup = PatientCheckup(
        current_mental_wellness=row[8],
        current_physical_wellness=row[9],
        current_pain_level=row[10],
    )
    previous_day_feedback = PreviousDayFeedback(
        previous_day_exercise_rating=row[11],
        previous_day_exercises={},
    )
    daily_info = ModelPayload(
        surgery_type=row[2],
        surgery_name=row[3],
        surgery_date=row[4],
        days_since_surgery=row[5],
        biomarkers=biomarkers.model_dump(),
        bod_checkup=bod_checkup.model_dump(),
        previous_day_feedback=previous_day_feedback.model_dump(),
    )

    return daily_info


def list_all_data(conn: sqlite3.Connection) -> list:
    """Retrieve all patient data from the database."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patient_data")
    return cursor.fetchall()
