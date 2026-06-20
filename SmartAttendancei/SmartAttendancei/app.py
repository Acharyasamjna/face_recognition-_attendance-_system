import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
import csv
from datetime import datetime
import cv2
import time
import pickle
from openpyxl import Workbook
import sqlite3

import sqlite3

# ---------------- DATABASE ----------------

def create_database():

    conn = sqlite3.connect(
        "attendance.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        StudentID TEXT,
        Name TEXT,
        Department TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        Name TEXT,
        Date TEXT,
        Time TEXT,
        Status TEXT
    )
    """)

    conn.commit()

    conn.close()

create_database()


@st.cache_resource
def load_model():
            with open("models/encodings.pkl", "rb") as f:
                return pickle.load(f)

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="Smart Attendance System",
    layout="centered",
    initial_sidebar_state="expanded"
)
# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

/* ================= APP ================= */

.stApp {
    background: linear-gradient(
        135deg,
        #0F172A,
        #111827,
        #1E293B
    );
}

/* ================= SIDEBAR ================= */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #1E1B4B,
        #312E81,
        #1E3A8A
    );
}
    border-right: 4px solid #00FFFF;
}
/* Navigation Heading */

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {

    color: #00FFFF !important;

    text-align: center;

    font-size: 26px !important;

    font-weight: bold;

    padding-bottom: 10px;

    border-bottom: 3px solid #00FFFF;
}

/* Radio Menu Container */

div[role="radiogroup"] {

    border: 2px solid #00BFFF;

    border-radius: 15px;

    padding: 10px;

    background-color: rgba(0,191,255,0.08);
}

/* Individual Menu Items */

div[role="radiogroup"] label {

    border: 1px solid #00BFFF;

    border-radius: 10px;

    padding: 10px;

    margin-bottom: 8px;

    background-color: #252540;
}

/* Hover Effect */

div[role="radiogroup"] label:hover {

    background-color: #00BFFF;

    color: white;

    transform: scale(1.02);

    transition: 0.3s;
}

/* Selected Menu */

div[role="radiogroup"] label[data-selected="true"] {

    border: 2px solid #00FFFF;

    background-color: #00BFFF;

    color: white;
}
/* ================= PAGE FIT ================= */

.block-container {
    width: 1200px !important;
    max-width: 1200px !important;
    margin: auto;
    padding-top: 0px !important;
    padding-bottom: 120px !important;
}

div.block-container {
    padding-top: 0px !important;
}
/* ================= TITLE ================= */
h1 {
    color: #00FFFF;
    text-align: center;
    font-size: 55px;
    font-weight: bold;
    margin-top: -50px;
    margin-bottom: 20px;
}
/* ================= BUTTONS ================= */

.stButton > button {

    background: linear-gradient(
        90deg,
        #00BFFF,
        #00FFFF
    );

    color: white;

    border-radius: 12px;

    border: none;

    height: 45px;

    font-weight: bold;

    width: 100%;
}

/* ================= HIDE STREAMLIT ================= */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}


header {
    display: none !important;
}

[data-testid="stHeader"] {
    display: none !important;
}

div.block-container {
    padding-top: 0rem !important;
}

/* ================= MOVING TEXT ================= */

.moving-text {

    font-size: 20px;

    font-weight: bold;

    white-space: nowrap;

    overflow: hidden;

    box-sizing: border-box;

    animation: moveText 20s linear infinite;

    color: #00FFFF;

    margin-top: 15px;
    
    text-align:center;
}

@keyframes moveText {

    0% {
        transform: translateX(100%);
        color: #00FFFF;
    }

    25% {
        color: #00FF7F;
    }

    50% {
        transform: translateX(-100%);
        color: #FFD700;
    }

    75% {
        color: #FF69B4;
    }

    100% {
        transform: translateX(100%);
        color: #00FFFF;
    }
}

/* ================= GLOW BOX ================= */

.glow-box {

    padding: 15px;

    border-radius: 12px;

    background: linear-gradient(
        90deg,
        #00FFFF,
        #00FF7F,
        #FFD700,
        #FF69B4
    );

    background-size: 300% 300%;

    animation: gradientMove 6s ease infinite;

    color: black;

    font-weight: bold;

   /* ADD THIS */

    text-align: center;

    margin-top: 20px;
   
margin-bottom: 35px;
font-size: 22px;
}



/* ================= METRICS ================= */
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 50px !important;
    font-weight: bold !important;
    color: #00FFFF !important;
}

.footer {
    position: fixed;
    bottom: 0;
    left: 60%;
    width: 100%;
    text-align: center;
    padding: 8px;
    background-color: #0E1117;
    color: #00FFFF;
    font-size: 20px;
    z-index: 999;
    transform: translateX(-50%);
    
  
}

/* ================= DATAFRAME ================= */

[data-testid="stDataFrame"] {

    border: 2px solid #00BFFF;

    border-radius: 10px;
}
.welcome-title {
    text-align: center;
    color: white;
    font-size: 36px;
    font-weight: bold;
    margin-top: 10px;
}

.system-desc {
    text-align: center;
    color: #00FFFF;
    font-size: 18px;
    font-weight: 500;
    margin-top: 10px;
    margin-bottom: 15px;
}


</style>
""", unsafe_allow_html=True)
# ---------------- TITLE ----------------
st.markdown(
    "<h1>📸 FACE RECOGNITION ATTENDANCE SYSTEM</h1>",
    unsafe_allow_html=True
)

# ---------------- LOGIN SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- DYNAMIC MENU ----------------

if st.session_state.logged_in:

    menu = [
        "Home",
        "Register Student",
        "Registered Students",
        "Train Model",
        "Attendance Report",
        "Unknown Faces"
    ]

else:

    menu = [
        "Home",
        "Admin Login",
        "Student Attendance"
    ]


st.sidebar.title("📋 Navigation")

choice = st.sidebar.radio(
    "Go To",
    menu
)

st.sidebar.markdown("---")

st.sidebar.info(
    "🤖 Smart Face Recognition Attendance"
)


# ---------------- LOGOUT BUTTON ----------------
if st.session_state.logged_in:

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False

        st.success("Logged out successfully")

        st.rerun()

## =========================================================
# HOME PAGE
# =========================================================
if choice == "Home":


    current_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    st.info(
        f"Current Date & Time : {current_time}"
    )
    st.markdown("""
    <h2 class="welcome-title">
    Welcome to smart attendance system
    </h2>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="moving-text">
    🚀 AI Powered Smart Face Recognition Attendance System 🚀
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="glow-box">
    Real-Time Face Detection • Smart Attendance • AI Monitoring • Secure Recognition
    </div>
    """, unsafe_allow_html=True)

    # ---------------- STUDENT COUNT ----------------
    dataset_count = 0

    if os.path.exists("dataset"):

        dataset_count = len([
            folder
            for folder in os.listdir("dataset")
            if os.path.isdir(
                os.path.join("dataset", folder)
            )
        ])

    # ---------------- TODAY ATTENDANCE ----------------
    present_count = 0
    absent_count = 0

    if os.path.exists("attendance.csv"):

        df = pd.read_csv("attendance.csv")



        if not df.empty:

            today = datetime.now().strftime(
                "%d-%m-%Y"
            )

            today_df = df[
                df["Date"] == today
            ]

            present_count = len(
                today_df[
                    today_df["Status"] == "Present"
                ]
            )

            absent_count = len(
                today_df[
                    today_df["Status"] == "Absent"
                ]
            )

    # ---------------- DASHBOARD METRICS ----------------
    attendance_rate = 0

    if (present_count + absent_count) > 0:
        attendance_rate = round(
            (
                    present_count /
                    (present_count + absent_count)
            ) * 100,
            2
        )

    st.markdown("""
    <h3 style='text-align:center;color:#00FFFF;'>
    📊 Today's Attendance Summary
    </h3>
    """, unsafe_allow_html=True)

    col1, col2, col3,col4 = st.columns(4)

    col1.metric(
        "STUDENTS",
        dataset_count
    )

    col2.metric(
        "PRESENT TODAY",
        present_count
    )

    col3.metric(
        "ABSENT TODAY",
        absent_count
    )
    col4.metric(
        "ATTENDANCE %",
        f"{attendance_rate:.1f}%"
    )

# =========================================================
# LOGIN PAGE
# =========================================================
elif choice == "Admin Login":

    st.subheader("Admin Login")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    # ---------------- LOGIN ----------------
    if st.button("Login"):

        if os.path.exists("admin.csv"):

            admin_df = pd.read_csv("admin.csv")

            saved_username = admin_df.loc[0, "Username"]

            saved_password = str(
                admin_df.loc[0, "Password"]
            )

            if (
                    username.strip() == saved_username
                    and
                    password.strip() == saved_password
            ):

                st.session_state.logged_in = True

                st.success("Login Successful")

                st.rerun()

            else:

                st.error("Invalid Credentials")

        else:

            st.error("admin.csv file not found")

    st.markdown("---")

    # ---------------- FORGOT PASSWORD ----------------
    if st.button("Forgot Password"):
        st.session_state.show_reset = True

    if "show_reset" not in st.session_state:
        st.session_state.show_reset = False

    if st.session_state.show_reset:

        st.subheader("Reset Password")

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button("Update Password"):

            if new_password == confirm_password:

                admin_df = pd.DataFrame({
                    "Username": ["admin"],
                    "Password": [new_password]
                })

                admin_df.to_csv(
                    "admin.csv",
                    index=False
                )


                st.success(
                    "Password Updated Successfully"
                )

                st.session_state.show_reset = False

            else:

                st.error(
                    "Passwords do not match"
                )

# =========================================================
# Admin Protected Pages
protected_pages = [
    "Register Student",
    "Registered Students",
    "Train Model",
    "Attendance Report",
    "Unknown Faces"
]

if choice in protected_pages and not st.session_state.logged_in:

    st.warning("Please login first")
    st.stop()



elif choice == "Register Student":

    st.subheader("Register Student")

    name = st.text_input("Student Name")

    student_id = st.text_input("Student ID")

    department = st.text_input("Department")

    photo = st.file_uploader(
        "Upload Student Photo",
        type=["jpg", "jpeg", "png"]
    )

    if photo is not None:

        st.image(
            photo,
            width=200
        )

    if st.button("Register"):

        if (
                name.strip() == ""
                or student_id.strip() == ""
                or department.strip() == ""
                or photo is None
        ):

            st.warning(
                "Please enter name and upload photo"
            )

        else:

            if not os.path.exists("dataset"):

                os.makedirs("dataset")

            folder_path = os.path.join(
                "dataset",
                name.strip()
            )

            os.makedirs(
                folder_path,
                exist_ok=True
            )

            students_file = "students.csv"

            if not os.path.exists(students_file):

                pd.DataFrame(
                    columns=[
                        "StudentID",
                        "Name",
                        "Department"
                    ]
                ).to_csv(
                    students_file,
                    index=False
                )

            students_df = pd.read_csv(
                students_file
            )

            if not (
                students_df["StudentID"]
                .astype(str)
                .eq(student_id)
                .any()
            ):

                new_student = pd.DataFrame([
                    [
                        student_id,
                        name,
                        department
                    ]
                ], columns=[
                    "StudentID",
                    "Name",
                    "Department"
                ])

                new_student.to_csv(
                    students_file,
                    mode="a",
                    header=False,
                    index=False
                )

                conn = sqlite3.connect("attendance.db")
                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO students
                    (StudentID, Name, Department)
                    VALUES (?, ?, ?)
                    """,
                    (
                        student_id,
                        name,
                        department
                    )
                )

                conn.commit()
                conn.close()

                image_path = os.path.join(
                    folder_path,
                    photo.name
                )

                with open(image_path, "wb") as f:
                    f.write(photo.getbuffer())

                # ---------------- IMAGE AUGMENTATION ----------------

                img = cv2.imread(image_path)

                flipped = cv2.flip(img, 1)

                bright = cv2.convertScaleAbs(
                    img,
                    alpha=1.2,
                    beta=30
                )

                dark = cv2.convertScaleAbs(
                    img,
                    alpha=0.8,
                    beta=-30
                )

                cv2.imwrite(
                    os.path.join(folder_path, "flip.jpg"),
                    flipped
                )

                cv2.imwrite(
                    os.path.join(folder_path, "bright.jpg"),
                    bright
                )

                cv2.imwrite(
                    os.path.join(folder_path, "dark.jpg"),
                    dark
                )

                st.success(
                    f"{name} Registered Successfully"
                )






    # =========================================================
    # START ATTENDANCE
    # =========================================================
elif choice == "Student Attendance":

        st.subheader("Student Attendance System")

        import cv2
        import face_recognition
        import pickle
        import numpy as np
        from datetime import datetime
        import csv




        # ---------------- MARK ABSENTEES ----------------
        def mark_absentees():

            today = datetime.now().strftime("%d-%m-%Y")

            all_students = os.listdir("dataset")

            # ---------------- READ ATTENDANCE ----------------
            if os.path.exists("attendance.csv"):

                df = pd.read_csv("attendance.csv")

            else:

                df = pd.DataFrame(
                    columns=["Name", "Date", "Time", "Status"]
                )

            # ---------------- PRESENT STUDENTS ----------------
            present_students = df[
                (df["Date"] == today)
                &
                (df["Status"] == "Present")
                ]["Name"].tolist()

            # ---------------- ABSENT STUDENTS ----------------
            absent_students = [
                student.upper()
                for student in all_students
                if student.upper() not in present_students
            ]

            # ---------------- SAVE ABSENTEES ----------------
            with open(
                    "attendance.csv",
                    "a",
                    newline=""
            ) as f:

                writer = csv.writer(f)

                existing_students = df[
                    df["Date"] == today
                    ]["Name"].tolist()

                for student in absent_students:

                    if student not in existing_students:
                        writer.writerow([
                            student,
                            today,
                            "-",
                            "Absent"
                        ])


        # ---------------- CHECK MODEL ----------------
        if not os.path.exists("models/encodings.pkl"):
            st.info("Attendance system not ready.")
            st.stop()

        # ---------------- LOAD MODEL ----------------
        with st.spinner("Loading Face Recognition Model..."):

            encodeListKnown, classNames, classifier = load_model()
        # ---------------- SESSION ----------------
        if "run_camera" not in st.session_state:
            st.session_state.run_camera = False

        col1, col2 = st.columns(2)

        # ---------------- START CAMERA ----------------
        if col1.button("Start Camera"):
            st.session_state.run_camera = True

            st.success("Camera Started")

        # ---------------- STOP CAMERA ----------------
        if col2.button("Stop Camera"):
            st.session_state.run_camera = False

            mark_absentees()

            st.success(
                "Attendance Completed"
            )


        # ---------------- ATTENDANCE FUNCTION ----------------
        def markAttendance(name):

            file_path = "attendance.csv"

            now = datetime.now()

            dateString = now.strftime('%d-%m-%Y')

            timeString = now.strftime('%H:%M:%S')

            # Create CSV if missing
            if not os.path.exists(file_path):
                df = pd.DataFrame(
                    columns=["Name", "Date", "Time", "Status"]
                )

                df.to_csv(
                    file_path,
                    index=False
                )



            # Read CSV
            df = pd.read_csv(file_path)

            # Remove old Absent record
            df = df[
                ~(
                        (df["Name"] == name)
                        &
                        (df["Date"] == dateString)
                        &
                        (df["Status"] == "Absent")
                )
            ]

            # Check if already Present
            already_present = (
                (
                        (df["Name"] == name)
                        &
                        (df["Date"] == dateString)
                        &
                        (df["Status"] == "Present")
                ).any()
            )

            # Add Present only once
            if not already_present:
                new_row = pd.DataFrame([
                    [name, dateString, timeString, "Present"]
                ], columns=[
                    "Name",
                    "Date",
                    "Time",
                    "Status"
                ])

                df = pd.concat(
                    [df, new_row],
                    ignore_index=True
                )

                df.to_csv(
                    file_path,
                    index=False
                )
                # Export to Excel
                if not os.path.exists("exports"):
                    os.makedirs("exports")

                df.to_excel(
                    "exports/attendance.xlsx",
                    index=False
                )

                # Save Attendance To SQLite

                conn = sqlite3.connect("attendance.db")

                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO attendance
                    (Name, Date, Time, Status)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        name,
                        dateString,
                        timeString,
                        "Present"
                    )
                )

                conn.commit()

                conn.close()


        # ---------------- CAMERA ----------------
        cap = cv2.VideoCapture(0,cv2.CAP_DSHOW)

        FRAME_WINDOW = st.image([])

        if "last_unknown_save" not in st.session_state:
            st.session_state.last_unknown_save = 0

        while st.session_state.run_camera:


            success, img = cap.read()
            #st.write("Success:", success)

            if not success:
                st.error("Camera not working")

                break

            imgS = cv2.resize(
                img,
                (0, 0),
                None,
                0.25,
                0.25
            )

            imgS = cv2.cvtColor(
                imgS,
                cv2.COLOR_BGR2RGB
            )

            facesCurFrame = face_recognition.face_locations(imgS)

            encodesCurFrame = face_recognition.face_encodings(
                imgS,
                facesCurFrame
            )

            for encodeFace, faceLoc in zip(
                    encodesCurFrame,
                    facesCurFrame
            ):

                prediction = classifier.predict(
                    [encodeFace]
                )

                name = prediction[0]

                probability = classifier.predict_proba(
                    [encodeFace]
                )

                confidence = int(
                    max(probability[0]) * 100
                )

                faceDis = face_recognition.face_distance(
                    encodeListKnown,
                    encodeFace
                )

                min_distance = min(faceDis)

                print("Predicted:", name)
                print("Confidence:", confidence)
                print("Distance:", min_distance)

                y1, x2, y2, x1 = faceLoc

                y1, x2, y2, x1 = (
                    y1 * 4,
                    x2 * 4,
                    y2 * 4,
                    x1 * 4
                )

                confidence_text = f"{confidence}%"

                if confidence > 30 and min_distance < 0.55:

                    name = name.upper()

                    confidence_text = f"{confidence}%"

                    markAttendance(name)

                else:

                    name = "Unknown"

                    confidence_text = "Unknown Face"

                    if not os.path.exists("unknown"):
                        os.makedirs("unknown")

                    filename = os.path.join(
                        "unknown",
                        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    )

                    if time.time() - st.session_state.last_unknown_save > 10:
                        cv2.imwrite(
                            filename,
                            img
                        )

                        st.session_state.last_unknown_save = time.time()

                cv2.rectangle(
                    img,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    img,
                    name,
                    (x1, y2 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    img,
                    confidence_text,
                    (x1, y2 + 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

            FRAME_WINDOW.image(
                img,
                channels="BGR"
            )

        cap.release()

        cv2.destroyAllWindows()

# =========================================================
# ATTENDANCE REPORT
# =========================================================
elif choice == "Attendance Report":

    st.subheader("Attendance Report")

    try:

        # ---------------- READ CSV ----------------
        if (
                not os.path.exists("attendance.csv")
                or
                os.path.getsize("attendance.csv") == 0
        ):
            df = pd.DataFrame(
                columns=["Name", "Date", "Time", "Status"]
            )

            df.to_csv(
                "attendance.csv",
                index=False
            )

        df = pd.read_csv("attendance.csv")

        # ---------------- DATE FILTER ----------------
        selected_date = st.selectbox(
            "Filter By Date",
            ["All"] + sorted(df["Date"].unique().tolist())
        )

        if selected_date != "All":
            df = df[
                df["Date"] == selected_date
                ]

        # ---------------- METRICS ----------------
        col1, col2 = st.columns(2)

        col1.metric(
            "Total Records",
            len(df)
        )

        col2.metric(
            "Unique Students",
            df["Name"].nunique()
        )


        # ---------------- SHOW DATA ----------------
        st.dataframe(
            df,
            width="stretch"
        )



        # ---------------- DOWNLOAD CSV ----------------
        csv = df.to_csv(
            index=False
        ).encode('utf-8')

        st.download_button(
            "Download Attendance CSV",
            csv,
            "attendance.csv",
            "text/csv"
        )

        if os.path.exists("exports/attendance.xlsx"):
            with open(
                    "exports/attendance.xlsx",
                    "rb"
            ) as file:
                st.download_button(
                    label="Download Attendance Excel",
                    data=file,
                    file_name="attendance.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )




        # ---------------- ATTENDANCE PERCENTAGE ----------------
        st.subheader("Attendance Percentage")

        student = st.selectbox(
            "Select Student",
            df["Name"].unique()
        )

        total_days = df["Date"].nunique()

        present_days = df[
            (df["Name"] == student)
            &
            (df["Status"] == "Present")
            ]["Date"].nunique()

        percentage = (
            present_days / total_days
        ) * 100 if total_days > 0 else 0

        st.metric(
            "Attendance %",
            f"{percentage:.2f}%"
        )
        # ---------------- BAR CHART ----------------

        fig, ax = plt.subplots(
            figsize=(2.5, 2.5)
        )

        df["Name"].value_counts().plot(
            kind="bar",
            ax=ax
        )
        plt.xticks(
            rotation=45,
            ha="right",
            fontsize=8
        )


        # ---------------- PIE CHART ----------------

        st.subheader("Attendance Status Chart")

        status_counts = df["Status"].value_counts()

        fig2, ax2 = plt.subplots(
            figsize=(2.5, 2.5)
        )

        ax2.pie(
            status_counts,
            labels=status_counts.index,
            autopct='%1.1f%%'
        )

        ax2.axis("equal")

        # ---------------- SHOW CHARTS ----------------

        col1, col2 = st.columns(2)

        with col1:
            st.pyplot(fig)

        with col2:
            st.pyplot(fig2)

    except Exception as e:

        st.error(f"Error: {e}")
# =========================================================
# REGISTERED STUDENTS
# =========================================================
elif choice == "Registered Students":

    st.subheader("Registered Students")

    if os.path.exists("students.csv"):

        df = pd.read_csv("students.csv")

        # ---------------- SEARCH STUDENT ----------------
        search = st.text_input(
            "Search Student"
        )

        if search:
            df = df[
                df["Name"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                df["StudentID"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
                ]

        st.dataframe(
            df,
            width="stretch"
        )

        # ---------------- CHECK EMPTY DATAFRAME ----------------
        if df.empty:

            st.warning(
                "No students found."
            )

        else:

            # =========================================================
            # EDIT STUDENT DETAILS
            # =========================================================

            st.subheader(
                "Edit Student Details"
            )

            student_to_edit = st.selectbox(
                "Select Student To Edit",
                df["Name"].tolist()
            )

            selected_row = df[
                df["Name"] == student_to_edit
                ].iloc[0]

            new_name = st.text_input(
                "Student Name",
                selected_row["Name"]
            )

            new_id = st.text_input(
                "Student ID",
                str(selected_row["StudentID"])
            )

            new_department = st.text_input(
                "Department",
                selected_row["Department"]
            )

            if st.button(
                    "Update Student"
            ):

                old_name = selected_row["Name"]

                df.loc[
                    df["Name"] == old_name,
                    "Name"
                ] = new_name

                df.loc[
                    df["StudentID"] == selected_row["StudentID"],
                    "StudentID"
                ] = new_id

                df.loc[
                    df["Name"] == new_name,
                    "Department"
                ] = new_department

                df.to_csv(
                    "students.csv",
                    index=False
                )

                old_folder = os.path.join(
                    "dataset",
                    old_name
                )

                new_folder = os.path.join(
                    "dataset",
                    new_name
                )

                if (
                        old_name != new_name
                        and
                        os.path.exists(old_folder)
                ):
                    os.rename(
                        old_folder,
                        new_folder
                    )

                st.success(
                    "Student Updated Successfully"
                )

                st.rerun()

            # =========================================================
            # DELETE STUDENT
            # =========================================================

            selected_student = st.selectbox(
                "Select Student To Delete",
                df["Name"].tolist()
            )

            if st.button(
                    "Delete Student"
            ):

                import shutil

                df = df[
                    df["Name"] != selected_student
                    ]

                df.to_csv(
                    "students.csv",
                    index=False
                )

                folder_path = os.path.join(
                    "dataset",
                    selected_student
                )

                if os.path.exists(
                        folder_path
                ):
                    shutil.rmtree(
                        folder_path
                    )

                st.success(
                    f"{selected_student} deleted successfully"
                )

                st.rerun()

# =========================================================
# TRAIN MODEL
# =========================================================

elif choice == "Train Model":

    st.subheader("Train Face Recognition Model")

    if st.button("Train Model"):

        result = os.system("python train_model.py")

        st.write("Training Started...")

        if result == 0:
            st.success("Model Trained Successfully")
        else:
            st.error("Training Failed")

# ===============================================================================================
# UNKNOWN FACES PAGE
# ===============================================================================================
elif choice == "Unknown Faces":

    st.subheader("Unknown Face Monitoring")

    if os.path.exists("unknown"):

        images = os.listdir("unknown")

        total_unknown = len(images)

        st.metric(
            "Total Unknown Faces Detected",
            total_unknown
        )

        if total_unknown > 0:

            st.warning(
                "Unknown person activity detected."
            )

            cols = st.columns(3)

            for i, image in enumerate(images):

                image_path = os.path.join(
                    "unknown",
                    image
                )

                with cols[i % 3]:
                    st.image(
                        image_path,
                        caption=image,
                        width="stretch"
                    )

        else:

            st.success(
                "No unknown faces detected."
            )

    else:

        st.info(
            "No unknown faces detected."
        )
# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
© 2026 Smart Face Recognition Attendance System |
Python • OpenCV • Dlib • Streamlit
</div>
""", unsafe_allow_html=True)