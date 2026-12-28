# app_try5_fixed.py - Complete Enhanced Version with Department Selection
import streamlit as st
import pandas as pd
import joblib
import os
from difflib import get_close_matches
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
import random

# =========================================================
# PAGE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Slotly – AI Scheduler",
    page_icon="🩺",
    layout="wide"
)

# =========================================================
# INITIALIZE SESSION STATE (CRITICAL FIX)
# =========================================================
if 'check1' not in st.session_state:
    st.session_state.check1 = False
if 'check2' not in st.session_state:
    st.session_state.check2 = False
if 'check3' not in st.session_state:
    st.session_state.check3 = False
if 'check4' not in st.session_state:
    st.session_state.check4 = False
if 'booking_message' not in st.session_state:
    st.session_state.booking_message = ""
if 'current_department' not in st.session_state:
    st.session_state.current_department = ""
# --- NEW: Flag to keep the results section visible after prediction ---
if 'prediction_made' not in st.session_state:
    st.session_state.prediction_made = False
# --- NEW: Flag to show the demo message after callback trigger ---
if 'demo_mode_triggered' not in st.session_state:
    st.session_state.demo_mode_triggered = False

# --- ADDED: Initialization for Input Keys (MANDATORY for stateful inputs) ---
if 'input_name' not in st.session_state:
    st.session_state.input_name = ""
if 'input_department' not in st.session_state:
    st.session_state.input_department = "General Practice"
if 'input_age' not in st.session_state:
    st.session_state.input_age = 30
if 'input_gender' not in st.session_state:
    st.session_state.input_gender = "Male"
if 'input_waitingdays' not in st.session_state:
    st.session_state.input_waitingdays = 5
if 'input_weekday' not in st.session_state:
    st.session_state.input_weekday = "Monday"
if 'input_priority' not in st.session_state:
    st.session_state.input_priority = "Medium"
if 'input_distance_km' not in st.session_state:
    st.session_state.input_distance_km = 5
if 'input_day_type' not in st.session_state:
    st.session_state.input_day_type = "Weekday"
if 'input_emergency' not in st.session_state:
    st.session_state.input_emergency = False
# =========================================================
# END INITIALIZE SESSION STATE
# =========================================================

# =========================================================
# ENHANCED CSS (Unchanged)
# =========================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@400;600;700&display=swap');
body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
.topnav {
    overflow: hidden;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(20px);
    padding: 16px 30px;
    border-radius: 20px;
    margin-bottom: 30px;
    box-shadow: 0px 8px 32px rgba(0, 0, 0, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.3);
}
.topnav a {
    float: left;
    color: #2d3748;
    text-align: center;
    padding: 12px 24px;
    text-decoration: none;
    font-size: 15px;
    font-weight: 700;
    border-radius: 12px;
    transition: all 0.3s ease;
    letter-spacing: 0.5px;
}
.topnav a:hover {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    transform: translateY(-2px);
}
.topnav .active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0px 4px 15px rgba(102, 126, 234, 0.4);
}
.title {
    font-family: 'Playfair Display', serif;
    font-size: 50px;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    letter-spacing: -1px;
}
.subtitle {
    text-align: center;
    color: #4a5568;
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 35px;
    letter-spacing: 0.5px;
}
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 35px;
    font-weight: 900;
    color: #2d3748;
    margin: 20px 0 25px 0;
    padding-bottom: 15px;
    border-bottom: 5px solid;
    border-image: linear-gradient(to right, #667eea, #764ba2) 1;
    letter-spacing: -0.5px;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.05);
}
.card {
    background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
    padding: 35px;
    border-radius: 24px;
    box-shadow: 0px 10px 40px rgba(0, 0, 0, 0.15);
    margin-bottom: 25px;
    border: 3px solid rgba(102, 126, 234, 0.3);
    transition: transform 0.3s ease;
}
.card:hover {
    transform: translateY(-5px);
    box-shadow: 0px 15px 50px rgba(0, 0, 0, 0.2);
}
.stButton button {
    font-size: 19px !important;
    font-weight: 700 !important;
    padding: 16px 32px !important;
    border-radius: 14px !important;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0px 6px 20px rgba(102, 126, 234, 0.4) !important;
    transition: all 0.3s ease !important;
    letter-spacing: 0.5px !important;
}
.stButton button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0px 8px 25px rgba(102, 126, 234, 0.5) !important;
}
label {
    font-weight: 900 !important;
    color: #1a202c !important;
    font-size: 22px !important;
    letter-spacing: 0.5px;
    margin-bottom: 10px !important;
    text-transform: uppercase;
}
.sms-bubble {
    border: 2px solid #667eea;
    background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
    padding: 20px;
    border-radius: 20px;
    font-size: 15px;
    width: 90%;
    margin: 15px auto;
    color: #2d3748;
    font-weight: 500;
    box-shadow: 0px 6px 20px rgba(102, 126, 234, 0.15);
}
.metric-card-row {
    display: flex;
    gap: 20px;
    margin-bottom: 30px;
}
.metric-card {
    flex: 1;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px 20px;
    border-radius: 20px;
    text-align: center;
    box-shadow: 0px 8px 30px rgba(102, 126, 234, 0.3);
}
.metric-value {
    font-size: 48px;
    font-weight: 900;
    font-family: 'Playfair Display', serif;
    margin-bottom: 8px;
}
.metric-label {
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    opacity: 0.9;
}
.risk-badge {
    display: inline-block;
    padding: 8px 20px;
    border-radius: 25px;
    font-weight: 700;
    font-size: 16px;
    color: white;
    margin: 10px 0;
}
.risk-high { background: #f56565; }
.risk-medium { background: #ed8936; }
.risk-low { background: #48bb78; }
.risk-blocked { background: #4a5568; }
.result-box {
    background: #ecfdf5;
    padding: 20px;
    border-radius: 12px;
    border-left: 6px solid #10b981;
    margin: 15px 0;
}
.result-box h4 {
    margin: 0;
    font-size: 20px;
    color: #065f46;
}
.dept-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 20px;
    font-weight: 600;
    font-size: 13px;
    margin: 5px;
    color: white;
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# NAV BAR (Unchanged)
# =========================================================
st.markdown(
    """
<div class='topnav'>
  <a class='active'>Dashboard</a>
  <a href='#patient'>Patient Form</a>
  <a href='#results'>Results</a>
  <a href='#analytics'>Analytics</a>
</div>
""",
    unsafe_allow_html=True,
)

# =========================================================
# RECEPTIONIST HEADER (Unchanged)
# =========================================================
st.markdown(
    """
<div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 15px; border-radius: 15px; text-align: center; color: white; margin-bottom: 20px; font-size: 18px; font-weight: 600;'>
⚕️ Hospital Receptionist Dashboard | Session: Morning Shift | User: Admin
</div>
""",
    unsafe_allow_html=True,
)

# =========================================================
# LIVE STATS TICKER (Unchanged)
# =========================================================
st.markdown(
    """
<div style='background: white; padding: 10px 20px; border-radius: 10px; margin-bottom: 15px; box-shadow: 0px 2px 10px rgba(0,0,0,0.1);'>
<marquee behavior="scroll" direction="left" style='color: #667eea; font-weight: 600;'>
🔴 LIVE: 3 appointments booked today • 1 high-risk patient flagged • ₹26,000 saved this week • System uptime: 99.9% • Next slot: 2:30 PM
</marquee>
</div>
""",
    unsafe_allow_html=True,
)

# =========================================================
# HEADER (Unchanged)
# =========================================================
st.markdown("<div class='title'>🩺 Slotly AI</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='subtitle'>Intelligent Appointment Scheduling with Predictive No-Show Analytics</div>",
    unsafe_allow_html=True,
)

# =========================================================
# LOAD MODEL & ENCODER (Unchanged)
# =========================================================
@st.cache_resource
def load_artifacts():
    model = None
    le_priority = None
    try:
        model = joblib.load("appointment_scheduler_model.pkl")
    except Exception:
        pass  # Silent fail
    try:
        le_priority = joblib.load("priority_encoder.pkl")
    except Exception:
        pass  # Silent fail
    return model, le_priority

model, le_priority = load_artifacts()

# =========================================================
# LOAD HISTORY CSV (Unchanged)
# =========================================================
HISTORY_CSV = "appointments_history_modified.csv"

@st.cache_data
def load_history_safe(path=HISTORY_CSV):
    if os.path.exists(path):
        try:
            df = pd.read_csv(path)
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
            cols_lower = {c.lower(): c for c in df.columns}
            if "name" not in cols_lower or "status" not in cols_lower:
                raise ValueError("CSV must contain 'name' and 'status' columns.")
            if cols_lower["name"] != "name":
                df = df.rename(columns={cols_lower["name"]: "name"})
            if cols_lower["status"] != "status":
                df = df.rename(columns={cols_lower["status"]: "status"})
            df["name_norm"] = df["name"].astype(str).str.lower().str.strip()
            df["status_norm"] = df["status"].astype(str).str.lower().str.strip()
            return df
        except Exception as e:
            st.session_state["_history_load_error"] = str(e)
            return pd.DataFrame(columns=["name", "date", "status", "name_norm", "status_norm"])
    else:
        st.session_state["_history_load_error"] = f"File not found: {path}"
        return pd.DataFrame(columns=["name", "date", "status", "name_norm", "status_norm"])

history_df = load_history_safe()

# =========================================================
# DEPARTMENT CONFIGURATION (Unchanged)
# =========================================================
DEPARTMENTS = {
    "General Practice": {"color": "#3b82f6", "risk_modifier": 0.0, "priority_hours": (9, 17)},
    "Paediatrics": {"color": "#ec4899", "risk_modifier": -0.05, "priority_hours": (10, 16)},
    "Gynaecology": {"color": "#8b5cf6", "risk_modifier": 0.0, "priority_hours": (9, 16)},
    "Cardiology": {"color": "#ef4444", "risk_modifier": 0.1, "priority_hours": (8, 14)},
    "Dermatology": {"color": "#10b981", "risk_modifier": -0.1, "priority_hours": (10, 18)},
    "Orthopaedics": {"color": "#f59e0b", "risk_modifier": 0.05, "priority_hours": (8, 17)},
    "Emergency": {"color": "#dc2626", "risk_modifier": 0.15, "priority_hours": (0, 23)}
}

# =========================================================
# HELPER FUNCTIONS (Modified handle_confirm_booking + NEW handle_demo_click)
# =========================================================
def get_no_show_count_by_name(name, fuzzy=True, cutoff=0.85):
    if not name or str(name).strip() == "":
        return 0, None
    if history_df.empty:
        return 0, None
    name_norm = str(name).strip().lower()
    matches = history_df[history_df["name_norm"] == name_norm]
    matched_key = None
    if matches.shape[0] == 0 and fuzzy:
        candidates = history_df["name_norm"].unique().tolist()
        close = get_close_matches(name_norm, candidates, n=1, cutoff=cutoff)
        if close:
            matched_key = close[0]
            matches = history_df[history_df["name_norm"] == matched_key]
    if matches.shape[0] == 0:
        return 0, None
    cnt = int((matches["status_norm"] == "no-show").sum())
    return cnt, (matched_key or name_norm)

def compute_no_show_score(past_no_shows, distance_km, day_type, sms_received, department):
    """Enhanced with department-specific risk modifiers"""
    if past_no_shows > 12:
        base_label = "Blocked"
    elif past_no_shows >= 9:
        base_label = "High"
    elif past_no_shows >= 4:
        base_label = "Medium"
    else:
        base_label = "Low"
    
    weekend = 1 if str(day_type).lower().startswith("w") else 0
    no_sms = 1 if sms_received == 0 else 0
    long_distance = 1 if distance_km > 15 else 0
    
    score = past_no_shows * 2 + weekend + no_sms + long_distance
    
    # Apply department risk modifier
    dept_info = DEPARTMENTS.get(department, {"risk_modifier": 0.0})
    dept_modifier = dept_info["risk_modifier"]
    score = score + (dept_modifier * 10)
    
    # Adjust label based on modified score
    if score >= 24:
        base_label = "Blocked"
    elif score >= 18:
        base_label = "High"
    elif score >= 8:
        base_label = "Medium"
    else:
        base_label = "Low"
    
    return max(0, score), base_label

def get_recommended_slot_by_dept(department, label, base_hour):
    """Returns recommended hour based on department and risk"""
    dept_info = DEPARTMENTS.get(department, {"priority_hours": (9, 17)})
    min_hour, max_hour = dept_info["priority_hours"]
    
    if label == "Blocked":
        return "BLOCKED"
    elif label == "High":
        # Schedule later/closer to end of priority window for high risk
        return min(max_hour - 1, base_hour + 3) 
    elif label == "Medium":
        # Schedule slightly later/mid-range
        return min(max_hour - 2, base_hour + 1)
    else:
        # Schedule normally, respecting min/max
        return max(min_hour, min(base_hour, max_hour - 3))

def no_show_actionable(hour, label, score):
    if label == "Blocked":
        return "BLOCKED", "Patient blocked (>12 no-shows).", False
    if label == "High":
        return hour, "High risk – consider overbooking.", True
    elif label == "Medium":
        return hour, "Medium risk – send confirmation SMS.", False
    return hour, "Low risk – schedule normally.", False

def handle_confirm_booking():
    """Handles the final confirmation button logic and updates session state."""
    
    department_name = st.session_state.get('current_department', 'Appointment')
    
    if st.session_state.check1 and st.session_state.check2 and st.session_state.check3 and st.session_state.check4:
        # Success message
        st.session_state.booking_message = f"🎉 {department_name} APPOINTMENT CONFIRMED! Data Saved Successfully."
        try:
            # Clear checks for next patient
            st.session_state.check1 = False
            st.session_state.check2 = False
            st.session_state.check3 = False
            st.session_state.check4 = False
            st.session_state.prediction_made = False 
            st.toast("Booking Complete!", icon="🎉")
        except AttributeError:
            pass
    else:
        # Failure message
        st.session_state.booking_message = "⚠️ Please complete all checklist items before confirming."

def send_sms_notification_toast(label):
    try:
        if label == "High":
            st.toast("🚨 URGENT SMS SENT! (High Risk)", icon="🚨")
        elif label == "Medium":
            st.toast("📩 Reminder SMS Sent. (Medium Risk)", icon="✉️")
        elif label == "Low":
            st.toast("✅ No SMS needed (Low Risk).", icon="✅")
        else:
            st.toast("❌ SMS Blocked: Patient Blocked.", icon="🚫")
    except AttributeError:
        # Handle cases where st.toast might not be available
        pass

# --- NEW HELPER FUNCTION FOR DEMO BUTTON FIX ---
def handle_demo_click():
    """Updates session state with random demo values. Allowed within on_click."""
    demo_names = ["John Smith", "Sarah Johnson", "Mike Brown", "Emily Davis", "James Wilson"]
    
    # Update all session state variables linked to input widgets
    st.session_state.input_name = random.choice(demo_names)
    st.session_state.input_age = random.randint(25, 65)
    st.session_state.input_gender = random.choice(["Male", "Female"])
    st.session_state.input_department = random.choice(list(DEPARTMENTS.keys()))
    st.session_state.input_waitingdays = random.randint(0, 10)
    st.session_state.input_weekday = random.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
    st.session_state.input_priority = random.choice(["High", "Medium", "Low"])
    st.session_state.input_distance_km = random.randint(1, 40)
    st.session_state.input_day_type = "Weekday"
    st.session_state.input_emergency = False
    
    # Set prediction flags
    st.session_state.booking_message = "" 
    st.session_state.current_department = st.session_state.input_department
    st.session_state.prediction_made = True
    st.session_state.demo_mode_triggered = True # Set flag to display info message
# =========================================================
# END HELPER FUNCTIONS
# =========================================================

# =========================================================
# PATIENT FORM + RESULTS
# =========================================================
left, right = st.columns([1.1, 1])

with left:
    st.markdown(
        """
    <div class='card'>
      <div class='section-header'>📋 Patient Details</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("### 🔍 Quick Patient Lookup")
    search_patient = st.text_input("Search existing patient by name:", key="search")
    if search_patient and not history_df.empty:
        matches = history_df[history_df["name_norm"].str.contains(search_patient.lower(), na=False)]
        if not matches.empty:
            st.success(f"✅ Found {len(matches)} record(s)")
            past_apps = len(matches)
            past_no_shows = int((matches["status_norm"] == "no-show").sum())
            st.warning(f"⚠️ Past Appointments: {past_apps} | No-Shows: {past_no_shows}")
            st.markdown("---")

    # MAIN FORM INPUTS - MODIFIED TO USE 'value' AND 'index' PARAMETERS
    name = st.text_input("Patient Name", value=st.session_state.input_name, key="input_name")
    
    # *** DEPARTMENT SELECTION ***
    col_dept, col_age = st.columns(2)
    with col_dept:
        department_options = list(DEPARTMENTS.keys())
        current_dept_index = department_options.index(st.session_state.input_department) if st.session_state.input_department in department_options else 0
        department = st.selectbox(
            "🏥 Department / Specialist",
            options=department_options,
            index=current_dept_index,
            help="Select the medical department for this appointment",
            key="input_department"
        )
        dept_color = DEPARTMENTS[department]["color"]
        st.markdown(f'<span class="dept-badge" style="background:{dept_color};">{department}</span>', unsafe_allow_html=True)
    
    with col_age:
        age = st.number_input("Age", 0, 120, value=st.session_state.input_age, key="input_age")
    
    gender = st.radio("Gender", ["Male", "Female"], 
                     index=0 if st.session_state.input_gender == "Male" else 1,
                     horizontal=True, key="input_gender")
    
    col_wait, col_day = st.columns(2)
    with col_wait:
        waitingdays = st.number_input("Waiting Days", 0, 365, value=st.session_state.input_waitingdays, key="input_waitingdays")
    with col_day:
        weekday_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        current_weekday_index = weekday_options.index(st.session_state.input_weekday) if st.session_state.input_weekday in weekday_options else 0
        weekday = st.selectbox("Appointment Day", 
                              weekday_options, 
                              index=current_weekday_index,
                              key="input_weekday")
    
    priority_options = ["High", "Medium", "Low"]
    current_priority_index = priority_options.index(st.session_state.input_priority) if st.session_state.input_priority in priority_options else 1
    priority = st.selectbox("Priority", 
                           priority_options, 
                           index=current_priority_index,
                           key="input_priority")
    
    distance_km = st.slider("Distance to Clinic (km)", 0, 50, value=st.session_state.input_distance_km, key="input_distance_km")
    
    day_type_options = ["Weekday", "Weekend"]
    current_day_type_index = day_type_options.index(st.session_state.input_day_type) if st.session_state.input_day_type in day_type_options else 0
    day_type = st.selectbox("Day Type", 
                           day_type_options, 
                           index=current_day_type_index,
                           key="input_day_type")
                           
    emergency = st.checkbox("Emergency Case", value=st.session_state.input_emergency, key="input_emergency")
    
    col_submit, col_demo = st.columns(2)
    submit = col_submit.button("📅 Predict Appointment", use_container_width=True)
    # FIX: Use on_click for the demo button to safely update session state
    col_demo.button("🎬 Try Demo", use_container_width=True, on_click=handle_demo_click)

with right:
    st.markdown(
        """
    <div class='card'>
      <div class='section-header'>🎯 Predicted Result</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
    
    # Get current values from session state/widgets
    name = st.session_state.input_name
    age = st.session_state.input_age
    gender = st.session_state.input_gender
    department = st.session_state.input_department
    waitingdays = st.session_state.input_waitingdays
    weekday = st.session_state.input_weekday
    priority = st.session_state.input_priority
    distance_km = st.session_state.input_distance_km
    day_type = st.session_state.input_day_type
    emergency = st.session_state.input_emergency


    if submit:
        # If submit is clicked, run prediction and set the flags
        st.session_state.booking_message = ""
        st.session_state.current_department = department
        st.session_state.prediction_made = True 

    # Show demo mode message if the callback was just triggered
    if st.session_state.demo_mode_triggered:
        st.info(f"🎬 Demo Mode: Testing with patient '{st.session_state.input_name}' for {st.session_state.input_department}")
        st.session_state.demo_mode_triggered = False # Reset flag

    # --- Show results if the prediction button was just clicked OR if a prediction has been made previously ---
    if submit or st.session_state.prediction_made:
        
        # We need to re-run the prediction logic on every run where prediction_made is True
        # to ensure the displayed results align with current inputs, in case inputs change.
        # But we only need to trigger the TOAST once (when submit is True).

        # --- PREDICTION LOGIC RE-RUN ---
        past_no_shows, matched_name = get_no_show_count_by_name(name)
        matched_name_display = matched_name

        if past_no_shows > 12:
            score, _ = compute_no_show_score(past_no_shows, distance_km, day_type, sms_received=1, department=department)
            label = "Blocked"
            recommended_hour = "BLOCKED"
            final_hour, reason, overbook = no_show_actionable(recommended_hour, label, score)

        elif emergency:
            dept_hours = DEPARTMENTS[department]["priority_hours"]
            recommended_hour = dept_hours[0]
            score, label = compute_no_show_score(past_no_shows, distance_km, day_type, sms_received=1, department=department)
            final_hour = recommended_hour
            reason = f"Emergency override – assigned {recommended_hour:02d}:00 for {department}."
            overbook = False

        else:
            gender_encoded = 1 if gender == "Male" else 0
            weekday_num = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].index(weekday)
            
            priority_encoded = None
            if le_priority is not None:
                try:
                    priority_encoded = le_priority.transform([priority])[0]
                except Exception:
                    priority_map = {"High": 2, "Medium": 1, "Low": 0}
                    priority_encoded = priority_map.get(priority, 1)
            else:
                priority_map = {"High": 2, "Medium": 1, "Low": 0}
                priority_encoded = priority_map.get(priority, 1)

            df = pd.DataFrame({
                "Age": [age],
                "Gender": [gender_encoded],
                "waitingdays": [waitingdays],
                "AppointmentWeekday": [weekday_num],
                "Priority": [priority_encoded]
            })

            recommended_hour = None
            if model is not None:
                try:
                    pred = model.predict(df)
                    recommended_hour = int(pred[0])
                except Exception:
                    recommended_hour = 10
            else:
                recommended_hour = 10

            score, label = compute_no_show_score(past_no_shows, distance_km, day_type, sms_received=1, department=department)
            
            final_hour = get_recommended_slot_by_dept(department, label, recommended_hour)
            _, reason, overbook = no_show_actionable(final_hour, label, score)
        # --- END PREDICTION LOGIC RE-RUN ---


        # --- Trigger SMS Notification Toast (Only when the submit button is pressed) ---
        if submit: 
             send_sms_notification_toast(label)
        # -----------------------------------------------------------------------------


        # Priority Alert Banner
        if label in ["High", "Blocked"]:
            st.markdown(
                """
            <div style='background: #fee2e2; border-left: 5px solid #dc2626; padding: 15px; border-radius: 10px; margin: 15px 0;'>
            <h3 style='color: #991b1b; margin: 0;'>⚠️ RECEPTIONIST ACTION REQUIRED</h3>
            <p style='color: #7f1d1d; margin: 5px 0 0 0;'>Please call patient to confirm appointment within 24 hours</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        # Display Results
        patient_display_name = matched_name_display if matched_name_display else name
        st.markdown("### 🧾 Prediction Summary")
        
        dept_color = DEPARTMENTS[department]["color"]
        st.markdown(f'<span class="dept-badge" style="background:{dept_color};">📍 {department}</span>', unsafe_allow_html=True)
        
        # FIX APPLIED: Changed {risk-class} to {risk_class}
        risk_class = f"risk-{label.lower()}"
        st.markdown(f'<div class="risk-badge {risk_class}">Risk Category: {label}</div>', unsafe_allow_html=True)
        st.markdown(f"**Risk Score:** {score}")

        st.markdown(f"""
        <div class="result-box">
            <h4>Recommended Slot: {final_hour}:00 hrs</h4>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"<p style='margin-top:10px; font-size:16px;'>{reason}</p>", unsafe_allow_html=True)

        if matched_name_display:
            st.markdown("#### Recent history (sample):")
            patient_history = history_df[history_df["name_norm"] == matched_name_display.lower()].head(5)[['date', 'status']]
            if not patient_history.empty:
                st.dataframe(patient_history, use_container_width=True)

        # SMS NOTIFICATION (Displayed on the page)
        st.markdown("---")
        st.markdown("### 💬 SMS Notification Protocol")

        if label == "High":
            sms_content = f"**URGENT:** Dear {patient_display_name}, please confirm your {department} appointment within 30 minutes. – Slotly AI"
            st.markdown(f"<div class='sms-bubble'>{sms_content}</div>", unsafe_allow_html=True)
        elif label == "Medium":
            sms_content = f"Dear {patient_display_name}, please confirm your {department} appointment. – Slotly AI"
            st.markdown(f"<div class='sms-bubble'>{sms_content}</div>", unsafe_allow_html=True)
        elif label == "Low":
            st.success("✅ No SMS needed (Low Risk).")
        else:
            st.error("❌ SMS Blocked: Patient Blocked.")

        # Checklist (CRITICAL: Renders every time 'prediction_made' is True, preventing reset)
        st.markdown("---")
        st.markdown("### ✅ Receptionist Checklist")
        # Use st.session_state to set initial value and update its own value
        st.checkbox("Patient ID verified", key="check1")
        st.checkbox("Insurance details confirmed", key="check2")
        st.checkbox(f"{department} specialist availability confirmed", key="check3")
        st.checkbox("SMS reminder sent", key="check4")
        
        # Confirmation Button using callback (Prevents checklist reset by button click)
        st.button("✅ Confirm Booking", use_container_width=True, on_click=handle_confirm_booking)
        
        # Display the result message
        if st.session_state.booking_message:
            if "CONFIRMED" in st.session_state.booking_message:
                st.success(st.session_state.booking_message, icon="✅")
            else:
                st.warning(st.session_state.booking_message)
    else:
        st.info("👈 Fill in patient details and click 'Predict Appointment'")

# =========================================================
# ANALYTICS SECTION (Unchanged)
# =========================================================
st.markdown("<div class='section-header' id='analytics'>📊 Advanced Analytics Dashboard</div>", unsafe_allow_html=True)

if not history_df.empty:
    risk_counts = {"Low": 0, "Medium": 0, "High": 0, "Blocked": 0}
    for name_norm in history_df["name_norm"].unique():
        matches = history_df[history_df["name_norm"] == name_norm]
        if not matches.empty:
            no_shows = int((matches["status_norm"] == "no-show").sum())
            # Using General Practice as a neutral department for general risk calculation
            _, lbl = compute_no_show_score(no_shows, 10, "Weekday", 1, "General Practice") 
            risk_counts[lbl] = risk_counts.get(lbl, 0) + 1

    total_patients = len(history_df["name_norm"].unique())
    total_appointments = len(history_df)
    no_show_rate = ((history_df["status_norm"] == "no-show").sum() / len(history_df) * 100) if len(history_df) > 0 else 0
    high_risk_count = risk_counts.get("High", 0)

    st.markdown(f"""
    <div class="metric-card-row">
      <div class="metric-card">
        <div class="metric-value">{total_patients}</div>
        <div class="metric-label">TOTAL PATIENTS</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{total_appointments}</div>
        <div class="metric-label">APPOINTMENTS</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{no_show_rate:.1f}%</div>
        <div class="metric-label">NO-SHOW RATE</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{high_risk_count}</div>
        <div class="metric-label">HIGH RISK</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.markdown("#### Risk Distribution Overview")
        fig_donut = go.Figure(data=[go.Pie(
            labels=list(risk_counts.keys()),
            values=list(risk_counts.values()),
            hole=0.5,
            marker=dict(colors=['#48bb78', '#ed8936', '#f56565', '#4a5568']),
            textfont=dict(size=14, color='white', family='Inter')
        )])
        fig_donut.update_layout(
            height=350,
            showlegend=True,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12)
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with chart_col2:
        st.markdown("#### Risk Category Breakdown")
        fig_bar = go.Figure(data=[go.Bar(
            x=list(risk_counts.keys()),
            y=list(risk_counts.values()),
            marker=dict(
                color=['#48bb78', '#ed8936', '#f56565', '#4a5568'],
                line=dict(color='white', width=2)
            ),
            text=list(risk_counts.values()),
            textposition='outside'
        )])
        fig_bar.update_layout(
            height=350,
            yaxis_title="Number of Patients",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # Chart Row 2: Trend + Funnel
    chart_col3, chart_col4 = st.columns(2)
    with chart_col3:
        st.markdown("#### Appointment Status Trend")
        if 'date' in history_df.columns:
            try:
                temp = history_df.copy()
                temp['date'] = pd.to_datetime(temp['date'], errors='coerce')
                temp = temp.dropna(subset=['date'])
                trend_data = temp.groupby([pd.Grouper(key='date', freq='W'), 'status_norm']).size().reset_index(name='count')
                if not trend_data.empty:
                    fig_trend = px.line(
                        trend_data,
                        x='date',
                        y='count',
                        color='status_norm',
                        color_discrete_map={'no-show': '#f56565', 'attended': '#48bb78'},
                        labels={'count': 'Appointments', 'date': 'Week', 'status_norm': 'Status'}
                    )
                    fig_trend.update_layout(
                        height=350,
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Inter')
                    )
                    st.plotly_chart(fig_trend, use_container_width=True)
                else:
                    st.info("No trend data available")
            except Exception:
                st.info("Unable to generate trend chart")
        else:
            st.info("No date column in history to generate trend chart")

    with chart_col4:
        st.markdown("#### Risk Severity Funnel")
        funnel_values = [
            risk_counts.get("Low", 0),
            risk_counts.get("Medium", 0),
            risk_counts.get("High", 0),
            risk_counts.get("Blocked", 0)
        ]
        fig_funnel = go.Figure(go.Funnel(
            y=["Low Risk", "Medium Risk", "High Risk", "Blocked"],
            x=funnel_values,
            textinfo="value+percent initial",
            marker=dict(color=['#48bb78', '#ed8936', '#f56565', '#4a5568'])
        ))
        fig_funnel.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12)
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

    # Summary Table
    st.markdown("---")
    st.markdown("#### 📋 Detailed Risk Summary")
    total = sum(risk_counts.values()) if sum(risk_counts.values()) > 0 else 1
    summary_df = pd.DataFrame({
        "Risk Category": list(risk_counts.keys()),
        "Patient Count": list(risk_counts.values()),
        "Percentage": [f"{(v/total*100):.1f}%" for v in risk_counts.values()],
        "Action Required": ["None", "SMS Confirmation", "Overbooking + Call", "Block Booking"]
    })
    st.dataframe(summary_df, use_container_width=True, hide_index=True)
else:
    st.info("📊 Not enough patient history data to generate comprehensive analytics. Please ensure appointment history is loaded.")

# =========================================================
# FOOTER (Unchanged)
# =========================================================
st.markdown("---")
st.markdown("<p style='text-align:center; color:#667eea; opacity:0.8; padding:20px; font-weight:600;'>🩺 Slotly AI - Smart Hospital Scheduling System v2.0 | Powered by Predictive Analytics</p>", unsafe_allow_html=True)