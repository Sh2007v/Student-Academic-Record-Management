
import streamlit as st
import sqlite3
import pandas as pd

# ---------------- DATABASE CONNECTION ----------------

conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    course TEXT,
    semester INTEGER,
    marks REAL
)
""")

conn.commit()


# ---------------- DATABASE FUNCTIONS ----------------

def add_student(roll_no, name, email, course, semester, marks):
    try:
        cursor.execute("""
        INSERT INTO students
        (roll_no, name, email, course, semester, marks)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (roll_no, name, email, course, semester, marks))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False


def get_students():
    return pd.read_sql_query(
        "SELECT * FROM students ORDER BY id DESC", conn
    )


def update_student(roll_no, name, email, course, semester, marks):
    cursor.execute("""
    UPDATE students
    SET name=?, email=?, course=?, semester=?, marks=?
    WHERE roll_no=?
    """, (name, email, course, semester, marks, roll_no))

    conn.commit()


def delete_student(roll_no):
    cursor.execute(
        "DELETE FROM students WHERE roll_no=?",
        (roll_no,)
    )
    conn.commit()


# ---------------- WEBSITE CONFIGURATION ----------------

st.set_page_config(
    page_title="Student Academic Record Management",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Academic Record Management")
st.caption("Manage student academic information efficiently.")

# ---------------- SIDEBAR ----------------

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Dashboard",
        "Register Student",
        "View Students",
        "Update Student",
        "Delete Student"
    ]
)

df = get_students()


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.header("Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Students", len(df))

    with col2:
        avg_marks = df["marks"].mean() if not df.empty else 0
        st.metric("Average Marks", f"{avg_marks:.2f}")

    with col3:
        courses = df["course"].nunique() if not df.empty else 0
        st.metric("Total Courses", courses)

    st.subheader("Recent Student Records")

    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No student records available yet.")


# ---------------- REGISTER STUDENT ----------------

elif menu == "Register Student":

    st.header("Register New Student")

    with st.form("register_form"):

        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        email = st.text_input("Email Address")

        course = st.selectbox(
            "Course",
            ["B.Tech", "BCA", "MCA", "BBA", "MBA", "Other"]
        )

        semester = st.number_input(
            "Semester", min_value=1, max_value=12, step=1
        )

        marks = st.number_input(
            "Marks (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.5
        )

        submit = st.form_submit_button("Register Student")

        if submit:

            if not roll_no.strip() or not name.strip():
                st.error("Roll Number and Name are required.")

            elif email.strip() and "@" not in email:
                st.error("Please enter a valid email address.")

            else:
                success = add_student(
                    roll_no.strip(),
                    name.strip(),
                    email.strip(),
                    course,
                    semester,
                    marks
                )

                if success:
                    st.success("Student registered successfully!")
                else:
                    st.error("Roll Number already exists!")


# ---------------- VIEW AND SEARCH STUDENTS ----------------

elif menu == "View Students":

    st.header("Student Records")

    df = get_students()

    if not df.empty:

        search = st.text_input("Search by Name or Roll Number")

        courses = ["All"] + sorted(
            df["course"].dropna().unique().tolist()
        )

        selected_course = st.selectbox(
            "Filter by Course", courses
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["name"].str.contains(
                    search, case=False, na=False
                ) |
                filtered_df["roll_no"].str.contains(
                    search, case=False, na=False
                )
            ]

        if selected_course != "All":
            filtered_df = filtered_df[
                filtered_df["course"] == selected_course
            ]

        # TABLE 1: PERSONAL INFORMATION

        st.subheader("1. Personal Information")

        personal_df = filtered_df[
            ["id", "roll_no", "name", "email", "course", "semester"]
        ]

        personal_df.columns = [
            "Student ID",
            "Roll Number",
            "Name",
            "Email",
            "Course",
            "Semester"
        ]

        st.dataframe(
            personal_df,
            use_container_width=True,
            hide_index=True
        )

        # TABLE 2: ACADEMIC MARKS

        st.subheader("2. Academic Marks")

        marks_df = filtered_df[
            ["id", "roll_no", "name", "marks"]
        ]

        marks_df.columns = [
            "Student ID",
            "Roll Number",
            "Student Name",
            "Marks (%)"
        ]

        st.dataframe(
            marks_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No student records found.")


# ---------------- UPDATE STUDENT ----------------

elif menu == "Update Student":

    st.header("Update Student Information")

    df = get_students()

    if not df.empty:

        roll_numbers = df["roll_no"].tolist()

        selected_roll = st.selectbox(
            "Select Student Roll Number",
            roll_numbers
        )

        student = df[
            df["roll_no"] == selected_roll
        ].iloc[0]

        with st.form("update_form"):

            name = st.text_input(
                "Student Name", value=student["name"]
            )

            email = st.text_input(
                "Email", value=student["email"] or ""
            )

            course_options = [
                "B.Tech", "BCA", "MCA", "BBA", "MBA", "Other"
            ]

            current_course = student["course"]

            course_index = (
                course_options.index(current_course)
                if current_course in course_options else 5
            )

            course = st.selectbox(
                "Course",
                course_options,
                index=course_index
            )

            semester = st.number_input(
                "Semester",
                min_value=1,
                max_value=12,
                value=int(student["semester"])
            )

            marks = st.number_input(
                "Marks",
                min_value=0.0,
                max_value=100.0,
                value=float(student["marks"])
            )

            update = st.form_submit_button("Update Record")

            if update:

                if not name.strip():
                    st.error("Student name cannot be empty.")

                elif email.strip() and "@" not in email:
                    st.error("Enter a valid email address.")

                else:
                    update_student(
                        selected_roll,
                        name.strip(),
                        email.strip(),
                        course,
                        semester,
                        marks
                    )

                    st.success("Student record updated successfully!")
                    st.rerun()

    else:
        st.info("No student records available.")


# ---------------- DELETE STUDENT ----------------

elif menu == "Delete Student":

    st.header("Delete Student Record")

    df = get_students()

    if not df.empty:

        roll_numbers = df["roll_no"].tolist()

        selected_roll = st.selectbox(
            "Select Roll Number to Delete",
            roll_numbers
        )

        student = df[
            df["roll_no"] == selected_roll
        ].iloc[0]

        st.write("### Student Details")

        st.write("Name:", student["name"])
        st.write("Course:", student["course"])
        st.write("Semester:", student["semester"])
        st.write("Marks:", student["marks"])

        confirm = st.checkbox(
            "I confirm that I want to delete this student record."
        )

        if st.button("Delete Student", type="primary"):

            if confirm:
                delete_student(selected_roll)

                st.success("Student record deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No student records available.")


# ---------------- FOOTER ----------------

st.sidebar.divider()
st.sidebar.caption("Student Academic Record Management")
st.sidebar.caption("Built using Python and Streamlit")
