import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).with_name("patients.db")

st.set_page_config(page_title="Medical Patient Assessment", page_icon="🏥", layout="wide")

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            visit_date TEXT,
            chief_complaints TEXT,
            past_history TEXT,
            family_history TEXT,
            allergies TEXT,
            bp TEXT,
            pulse TEXT,
            temperature TEXT,
            respiratory_rate TEXT,
            spo2 TEXT,
            general_examination TEXT,
            systemic_examination TEXT,
            nursing_assessment TEXT,
            diagnosis TEXT,
            treatment_plan TEXT,
            follow_up TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()

def read_records(search=""):
    with get_connection() as conn:
        if search.strip():
            return pd.read_sql_query(
                """SELECT * FROM patients
                   WHERE patient_name LIKE ? OR CAST(id AS TEXT) LIKE ?
                   ORDER BY visit_date DESC, id DESC""",
                conn, params=(f"%{search}%", f"%{search}%")
            )
        return pd.read_sql_query(
            "SELECT * FROM patients ORDER BY visit_date DESC, id DESC", conn
        )

def save_record(data):
    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO patients ({columns}) VALUES ({placeholders})",
            list(data.values())
        )
        conn.commit()
        return cur.lastrowid

init_db()

st.title("🏥 Medical Patient Assessment & Recording System")
st.caption("Educational demonstration app • Local SQLite database")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Choose a section", ["Register / Assess Patient", "View Patient Records", "About & Safety"])
    st.divider()
    st.caption("Records are stored in patients.db beside this app.")

if page == "Register / Assess Patient":
    st.header("New Patient Assessment")
    with st.form("patient_form", clear_on_submit=True):
        st.subheader("A. Patient Information")
        c1, c2, c3 = st.columns(3)
        with c1:
            name = st.text_input("Patient name *")
            age = st.number_input("Age", min_value=0, max_value=120, value=0, step=1)
        with c2:
            gender = st.selectbox("Gender", ["Not specified", "Female", "Male", "Other"])
            phone = st.text_input("Phone number")
        with c3:
            visit_date = st.date_input("Visit date", value=date.today())
            allergies = st.text_input("Known allergies")

        st.subheader("B. Medical History")
        c1, c2 = st.columns(2)
        with c1:
            complaints = st.text_area("Chief complaints")
            past_history = st.text_area("Past medical / surgical history")
        with c2:
            family_history = st.text_area("Family history")
            nursing_assessment = st.text_area("Nursing assessment")

        st.subheader("C. Vital Signs")
        v1, v2, v3, v4, v5 = st.columns(5)
        with v1:
            bp = st.text_input("Blood pressure", placeholder="e.g. 120/80 mmHg")
        with v2:
            pulse = st.text_input("Pulse", placeholder="beats/min")
        with v3:
            temperature = st.text_input("Temperature", placeholder="°C")
        with v4:
            rr = st.text_input("Respiratory rate", placeholder="breaths/min")
        with v5:
            spo2 = st.text_input("SpO₂", placeholder="%")

        st.subheader("D. Clinical Examination & Plan")
        general_exam = st.text_area("General examination findings")
        systemic_exam = st.text_area("Systemic examination findings")
        diagnosis = st.text_area("Provisional diagnosis / clinical impression")
        treatment = st.text_area("Treatment / care plan (document clinician-approved plan)")
        follow_up = st.text_area("Follow-up instructions / next review date")

        submitted = st.form_submit_button("💾 Save Patient Record", type="primary", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Please enter the patient's name.")
        else:
            record = {
                "patient_name": name.strip(),
                "age": int(age),
                "gender": gender,
                "phone": phone.strip(),
                "visit_date": str(visit_date),
                "chief_complaints": complaints.strip(),
                "past_history": past_history.strip(),
                "family_history": family_history.strip(),
                "allergies": allergies.strip(),
                "bp": bp.strip(),
                "pulse": pulse.strip(),
                "temperature": temperature.strip(),
                "respiratory_rate": rr.strip(),
                "spo2": spo2.strip(),
                "general_examination": general_exam.strip(),
                "systemic_examination": systemic_exam.strip(),
                "nursing_assessment": nursing_assessment.strip(),
                "diagnosis": diagnosis.strip(),
                "treatment_plan": treatment.strip(),
                "follow_up": follow_up.strip()
            }
            new_id = save_record(record)
            st.success(f"Record saved. Demo Patient Record ID: {new_id}")

elif page == "View Patient Records":
    st.header("Patient Records")
    search = st.text_input("Search by patient name or record ID")
    df = read_records(search)
    st.write(f"Records found: {len(df)}")
    if df.empty:
        st.info("No records found.")
    else:
        display_cols = ["id", "patient_name", "age", "gender", "visit_date", "chief_complaints", "diagnosis"]
        st.dataframe(df[display_cols], use_container_width=True, hide_index=True)
        selected_id = st.number_input("Enter record ID to view full details", min_value=1, step=1, value=1)
        match = df[df["id"] == selected_id]
        if not match.empty:
            st.subheader(f"Full record — ID {selected_id}")
            row = match.iloc[0]
            for label, col in [
                ("Patient name", "patient_name"), ("Age", "age"), ("Gender", "gender"),
                ("Phone", "phone"), ("Visit date", "visit_date"),
                ("Chief complaints", "chief_complaints"), ("Past history", "past_history"),
                ("Family history", "family_history"), ("Allergies", "allergies"),
                ("Blood pressure", "bp"), ("Pulse", "pulse"), ("Temperature", "temperature"),
                ("Respiratory rate", "respiratory_rate"), ("SpO₂", "spo2"),
                ("General examination", "general_examination"),
                ("Systemic examination", "systemic_examination"),
                ("Nursing assessment", "nursing_assessment"), ("Diagnosis", "diagnosis"),
                ("Treatment / care plan", "treatment_plan"), ("Follow-up", "follow_up")
            ]:
                value = row[col]
                st.markdown(f"**{label}:** {'' if pd.isna(value) else value}")
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ Download search results as CSV", csv, "patient_records_demo.csv", "text/csv")

elif page == "About & Safety":
    st.header("About this application")
    st.markdown("""
    This is a simple local demonstration of patient registration and clinical assessment.

    **Included:** patient details, medical history, allergies, vital signs, examination notes,
    nursing assessment, diagnosis/clinical impression, care plan, follow-up, search and CSV export.

    **Important safety notice**
    - This prototype is for learning and demonstration only.
    - Do not enter real patient-identifiable or confidential health information.
    - It does not include user accounts, role permissions, encryption, audit trails,
      secure backups, or regulatory validation.
    - Do not use it to make clinical decisions or as an official hospital record system.
    - A real deployment requires security, privacy, clinical governance and applicable
      Indian legal/compliance review, plus testing by qualified healthcare and IT professionals.
    """)
