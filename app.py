# app.py  -  StudentWell: Student Mental Health Database Management System
#
# Run with:  streamlit run app.py
# Needs:     pip install "streamlit>=1.35" mysql-connector-python pandas

import os
import re
from pathlib import Path

import mysql.connector
import pandas as pd
import sqlite3
import streamlit as st


# =====================================================
# PAGE SETTINGS & STYLE
# =====================================================

st.set_page_config(
    page_title="StudentWell Database",
    page_icon="🌿",
    layout="wide",
)

st.markdown(
    """
    <style>
        .banner {
            padding: 1.2rem 1.5rem;
            border-radius: 14px;
            background: linear-gradient(120deg, #1b7f5c, #2f9e8f 60%, #3b8ea5);
            color: #ffffff;
            margin-bottom: 1.2rem;
        }
        .banner h1 { margin: 0; font-size: 2rem; color: #ffffff; }
        .banner p  { margin: 0.2rem 0 0 0; opacity: 0.92; }
        div[data-testid="stMetric"] {
            border: 1px solid rgba(128,128,128,0.25);
            border-radius: 12px;
            padding: 0.8rem 1rem;
        }
    </style>
    <div class="banner">
        <h1>🌿 StudentWell</h1>
        <p>Student Mental Health Database Management System</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# SETTINGS & CONSTANTS
# =====================================================

DB_FILE = Path(__file__).parent / "student_mental_health.db"

# Defaults match the previous lab; can be overridden with environment variables
MYSQL_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "localhost"),
    "user": os.environ.get("MYSQL_USER", "studentuser"),
    "password": os.environ.get("MYSQL_PASSWORD", "studentpass"),
    "database": os.environ.get("MYSQL_DATABASE", "student_mental_health_db"),
}

PROGRAMMES = ["MCA", "MSC", "BCA", "Other"]
STRESS_LEVELS = ["Low", "Medium", "High"]

AGE_MIN, AGE_MAX = 15, 60
NAME_MAX, PROGRAMME_MAX = 100, 50   # match the MySQL VARCHAR sizes

COLUMNS = [
    "Student ID", "Name", "Age", "Programme",
    "Sleep Hours", "Stress Level", "Burnout Score",
]

NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'\-]*$")


# =====================================================
# DATABASE CONNECTION (DB-API)
# =====================================================

def get_connection(database):
    if database == "SQLite":
        return sqlite3.connect(DB_FILE)
    return mysql.connector.connect(**MYSQL_CONFIG)


def get_placeholder(database):
    return "?" if database == "SQLite" else "%s"


# =====================================================
# CREATE TABLE
# =====================================================

def create_table(database):
    conn = get_connection(database)
    cursor = conn.cursor()

    try:
        if database == "SQLite":
            query = """
                CREATE TABLE IF NOT EXISTS students (
                    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    programme TEXT,
                    sleep_hr REAL,
                    stress_level TEXT,
                    burnout_score REAL
                )
            """
        else:
            query = """
                CREATE TABLE IF NOT EXISTS students (
                    student_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    age INT,
                    programme VARCHAR(50),
                    sleep_hr FLOAT,
                    stress_level VARCHAR(20),
                    burnout_score FLOAT
                )
            """
        cursor.execute(query)
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# =====================================================
# CRUD FUNCTIONS (all queries are parameterized)
# =====================================================

def add_student(database, name, age, programme, sleep, stress, burnout):
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    query = f"""
        INSERT INTO students
        (name, age, programme, sleep_hr, stress_level, burnout_score)
        VALUES ({p}, {p}, {p}, {p}, {p}, {p})
    """

    try:
        cursor.execute(query, (name, age, programme, sleep, stress, burnout))
        conn.commit()
        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def add_students_bulk(database, rows):
    """Insert many rows in ONE transaction: all succeed or none do."""
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    query = f"""
        INSERT INTO students
        (name, age, programme, sleep_hr, stress_level, burnout_score)
        VALUES ({p}, {p}, {p}, {p}, {p}, {p})
    """

    try:
        cursor.executemany(query, rows)
        conn.commit()
        return len(rows)

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def get_students(database, programme=None, stress=None,
                 search_id=None, name_query=None):
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    query = """
        SELECT student_id, name, age, programme,
               sleep_hr, stress_level, burnout_score
        FROM students WHERE 1=1
    """
    values = []

    if programme and programme != "All":
        query += f" AND programme = {p}"
        values.append(programme)

    if stress and stress != "All":
        query += f" AND stress_level = {p}"
        values.append(stress)

    if search_id is not None:
        query += f" AND student_id = {p}"
        values.append(search_id)

    if name_query:
        query += f" AND name LIKE {p}"
        values.append(f"%{name_query}%")

    query += " ORDER BY student_id"

    try:
        cursor.execute(query, tuple(values))
        records = cursor.fetchall()
        return pd.DataFrame(records, columns=COLUMNS)

    finally:
        cursor.close()
        conn.close()


def student_exists(database, name, age, programme, exclude_id=None):
    """Duplicate check: same name + age + programme (case-insensitive name)."""
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    query = f"""
        SELECT COUNT(*) FROM students
        WHERE LOWER(name) = LOWER({p}) AND age = {p} AND programme = {p}
    """
    values = [name, age, programme]

    if exclude_id is not None:
        query += f" AND student_id <> {p}"
        values.append(exclude_id)

    try:
        cursor.execute(query, tuple(values))
        return cursor.fetchone()[0] > 0

    finally:
        cursor.close()
        conn.close()


def update_student(database, student_id, name, age,
                   programme, sleep, stress, burnout):
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    query = f"""
        UPDATE students
        SET name = {p}, age = {p}, programme = {p},
            sleep_hr = {p}, stress_level = {p}, burnout_score = {p}
        WHERE student_id = {p}
    """

    try:
        cursor.execute(
            query,
            (name, age, programme, sleep, stress, burnout, student_id),
        )
        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def delete_student(database, student_id):
    conn = get_connection(database)
    cursor = conn.cursor()
    p = get_placeholder(database)

    try:
        cursor.execute(
            f"DELETE FROM students WHERE student_id = {p}", (student_id,)
        )
        conn.commit()
        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# =====================================================
# VALIDATION & HELPERS
# =====================================================

def validate_student(name, age, programme, sleep, stress, burnout):
    """Return (errors, warnings). Errors block saving; warnings do not."""
    errors, warnings = [], []

    name = (name or "").strip()
    if not name:
        errors.append("Name is required.")
    elif len(name) < 2:
        errors.append("Name must be at least 2 characters.")
    elif len(name) > NAME_MAX:
        errors.append(f"Name must be at most {NAME_MAX} characters.")
    elif not NAME_PATTERN.match(name):
        errors.append(
            "Name may contain only letters, spaces, dots, hyphens "
            "and apostrophes, and must start with a letter."
        )

    programme = (programme or "").strip()
    if not programme:
        errors.append("Programme is required.")
    elif len(programme) > PROGRAMME_MAX:
        errors.append(f"Programme must be at most {PROGRAMME_MAX} characters.")

    if age is None or not (AGE_MIN <= age <= AGE_MAX):
        errors.append(f"Age must be between {AGE_MIN} and {AGE_MAX}.")

    if sleep is None or not (0 <= sleep <= 24):
        errors.append("Sleep hours must be between 0 and 24.")

    if stress not in STRESS_LEVELS:
        errors.append("Stress level must be Low, Medium or High.")

    if burnout is None or not (0 <= burnout <= 100):
        errors.append("Burnout score must be between 0 and 100.")

    # Soft checks (warnings only)
    if not errors:
        if sleep < 4:
            warnings.append("Sleep under 4 hours is unusually low. Please double-check.")
        elif sleep > 12:
            warnings.append("Sleep over 12 hours is unusually high. Please double-check.")
        if stress == "Low" and burnout >= 70:
            warnings.append("Stress is 'Low' but burnout is high (70+). Is this correct?")
        if stress == "High" and burnout < 30:
            warnings.append("Stress is 'High' but burnout is low (under 30). Is this correct?")

    return errors, warnings


def risk_label(score):
    if pd.isna(score):
        return "Unknown"
    if score >= 70:
        return "🔴 High"
    if score >= 40:
        return "🟡 Moderate"
    return "🟢 Low"


def safe_int(value, default):
    return default if pd.isna(value) else int(value)


def safe_float(value, default):
    return default if pd.isna(value) else float(value)


def safe_str(value, default=""):
    return default if pd.isna(value) or value is None else str(value)


def flash(message, kind="success"):
    """Store a message that survives st.rerun()."""
    st.session_state["flash"] = (kind, message)


def show_flash():
    if "flash" in st.session_state:
        kind, message = st.session_state.pop("flash")
        getattr(st, kind)(message)


def show_validation(errors, warnings):
    for e in errors:
        st.error(e)
    for w in warnings:
        st.warning(w)


def with_risk(df):
    out = df.copy()
    out["Risk Level"] = out["Burnout Score"].apply(risk_label)
    return out


def show_table(df):
    st.dataframe(
        with_risk(df),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Burnout Score": st.column_config.ProgressColumn(
                "Burnout Score", min_value=0, max_value=100, format="%.0f"
            ),
            "Sleep Hours": st.column_config.NumberColumn(format="%.1f h"),
        },
    )


# =====================================================
# SIDEBAR: DATABASE + NAVIGATION
# =====================================================

st.sidebar.header("⚙️ Settings")

database = st.sidebar.selectbox("Select Database", ["SQLite", "MySQL"])

try:
    create_table(database)
    st.sidebar.success(f"Connected to {database}")
except Exception as e:
    st.sidebar.error("Connection failed")
    st.error(f"Could not connect to {database}: {e}")
    st.stop()

st.sidebar.header("🧭 Navigation")

choice = st.sidebar.radio(
    "Choose an operation",
    ["📊 Dashboard", "➕ Create", "📋 Read", "✏️ Update",
     "🗑️ Delete", "📥 Import CSV"],
)

show_flash()


# =====================================================
# DASHBOARD
# =====================================================

if choice == "📊 Dashboard":

    st.header("📊 Dashboard")

    try:
        df = get_students(database)
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.stop()

    if df.empty:
        st.info("No records yet. Add students from the Create page.")
    else:
        high_stress = (df["Stress Level"] == "High").mean() * 100

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Students", len(df))
        c2.metric("Avg Sleep", f"{df['Sleep Hours'].mean():.1f} h")
        c3.metric("Avg Burnout", f"{df['Burnout Score'].mean():.1f}")
        c4.metric("High Stress", f"{high_stress:.0f}%")

        left, right = st.columns(2)

        with left:
            st.subheader("Students by stress level")
            counts = (
                df["Stress Level"].value_counts()
                .reindex(STRESS_LEVELS, fill_value=0)
            )
            st.bar_chart(counts)

        with right:
            st.subheader("Average burnout by programme")
            st.bar_chart(df.groupby("Programme")["Burnout Score"].mean())

        st.subheader("Sleep vs burnout")
        st.scatter_chart(
            df, x="Sleep Hours", y="Burnout Score", color="Stress Level"
        )

        at_risk = df[df["Burnout Score"] >= 70]
        st.subheader(f"⚠️ Students at high burnout risk ({len(at_risk)})")
        if at_risk.empty:
            st.success("No students currently have a burnout score of 70 or above.")
        else:
            show_table(at_risk)


# =====================================================
# CREATE
# =====================================================

elif choice == "➕ Create":

    st.header("➕ Add Student Record")

    with st.form("add_form", clear_on_submit=False):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Student Name *", max_chars=NAME_MAX)
            age = st.number_input(
                "Age *", min_value=AGE_MIN, max_value=AGE_MAX, value=20
            )
            programme = st.selectbox("Programme *", PROGRAMMES)
            other_programme = st.text_input(
                "If Programme is 'Other', specify it here",
                max_chars=PROGRAMME_MAX,
            )

        with col2:
            sleep = st.number_input(
                "Sleep Hours (per night) *", min_value=0.0,
                max_value=24.0, value=7.0, step=0.5
            )
            stress = st.selectbox("Stress Level *", STRESS_LEVELS)
            burnout = st.slider("Burnout Score *", 0, 100, 50)

        submitted = st.form_submit_button("Add Student", type="primary")

    if submitted:
        final_programme = (
            other_programme.strip() if programme == "Other" else programme
        )
        if programme == "Other" and not final_programme:
            final_programme = ""   # triggers the 'Programme is required' error

        errors, warnings = validate_student(
            name, age, final_programme, sleep, stress, burnout
        )

        if not errors:
            try:
                if student_exists(database, name.strip(), age, final_programme):
                    errors.append(
                        "A student with the same name, age and programme "
                        "already exists."
                    )
            except Exception as e:
                errors.append(f"Could not check for duplicates: {e}")

        show_validation(errors, warnings)

        if not errors:
            try:
                new_id = add_student(
                    database, name.strip(), age, final_programme,
                    sleep, stress, burnout,
                )
                st.success(
                    f"✅ {name.strip()} added successfully (Student ID {new_id})."
                )
            except Exception as e:
                st.error(f"Error adding record: {e}")


# =====================================================
# READ
# =====================================================

elif choice == "📋 Read":

    st.header("📋 View Student Records")

    try:
        all_students = get_students(database)

        if all_students.empty:
            st.info("No student records available.")
        else:
            with st.container(border=True):
                st.markdown("**🔎 Search & filter**")

                r1c1, r1c2, r1c3 = st.columns(3)

                with r1c1:
                    name_query = st.text_input("Search by name")
                with r1c2:
                    search_id = st.text_input("Search by Student ID")
                with r1c3:
                    sort_by = st.selectbox(
                        "Sort by",
                        ["Student ID", "Name", "Age", "Sleep Hours",
                         "Burnout Score"],
                    )

                r2c1, r2c2, r2c3 = st.columns(3)

                with r2c1:
                    programmes = ["All"] + sorted(
                        all_students["Programme"].dropna().unique().tolist()
                    )
                    selected_programme = st.selectbox(
                        "Programme", programmes
                    )
                with r2c2:
                    stress_levels = ["All"] + sorted(
                        all_students["Stress Level"].dropna().unique().tolist()
                    )
                    selected_stress = st.selectbox(
                        "Stress Level", stress_levels
                    )
                with r2c3:
                    burnout_range = st.slider(
                        "Burnout range", 0, 100, (0, 100)
                    )

                descending = st.checkbox("Sort descending")

            id_value = None
            invalid_id = False

            if search_id.strip():
                if search_id.strip().isdigit():
                    id_value = int(search_id.strip())
                else:
                    invalid_id = True
                    st.warning("Student ID must be a whole number.")

            if not invalid_id:
                filtered = get_students(
                    database,
                    selected_programme,
                    selected_stress,
                    id_value,
                    name_query.strip() or None,
                )

                filtered = filtered[
                    filtered["Burnout Score"].isna()
                    | filtered["Burnout Score"].between(*burnout_range)
                ]

                filtered = filtered.sort_values(
                    sort_by, ascending=not descending
                )

                st.subheader("Student Records")

                if filtered.empty:
                    st.info("No matching records found.")
                else:
                    show_table(filtered)
                    st.success(
                        f"Showing {len(filtered)} of {len(all_students)} "
                        f"student record(s)."
                    )
                    st.download_button(
                        "⬇️ Download results as CSV",
                        filtered.to_csv(index=False).encode("utf-8"),
                        file_name="students.csv",
                        mime="text/csv",
                    )

    except Exception as e:
        st.error(f"Error retrieving records: {e}")


# =====================================================
# UPDATE
# =====================================================

elif choice == "✏️ Update":

    st.header("✏️ Update Student Record")

    try:
        students = get_students(database)

        if students.empty:
            st.info("No student records available to update.")
        else:
            labels = dict(zip(students["Student ID"], students["Name"]))

            selected_id = st.selectbox(
                "Select student",
                students["Student ID"].tolist(),
                format_func=lambda i: f"ID {i} - {labels[i]}",
            )

            record = students[students["Student ID"] == selected_id].iloc[0]
            k = f"upd_{database}_{selected_id}"   # fresh widgets per student

            with st.form(f"update_form_{k}"):

                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "Student Name *", value=safe_str(record["Name"]),
                        max_chars=NAME_MAX, key=f"{k}_name",
                    )
                    age = st.number_input(
                        "Age *", min_value=AGE_MIN, max_value=AGE_MAX,
                        value=min(max(safe_int(record["Age"], 20), AGE_MIN), AGE_MAX),
                        key=f"{k}_age",
                    )

                    programmes = list(PROGRAMMES)
                    current_programme = safe_str(record["Programme"], "Other")
                    if current_programme and current_programme not in programmes:
                        programmes.append(current_programme)

                    programme = st.selectbox(
                        "Programme *", programmes,
                        index=programmes.index(current_programme),
                        key=f"{k}_prog",
                    )

                with col2:
                    sleep = st.number_input(
                        "Sleep Hours *", min_value=0.0, max_value=24.0,
                        value=min(safe_float(record["Sleep Hours"], 7.0), 24.0),
                        step=0.5, key=f"{k}_sleep",
                    )

                    stress_options = list(STRESS_LEVELS)
                    current_stress = safe_str(record["Stress Level"], "Medium")
                    if current_stress not in stress_options:
                        stress_options.append(current_stress)

                    stress = st.selectbox(
                        "Stress Level *", stress_options,
                        index=stress_options.index(current_stress),
                        key=f"{k}_stress",
                    )

                    burnout = st.slider(
                        "Burnout Score *", 0, 100,
                        int(min(max(safe_float(record["Burnout Score"], 50.0), 0), 100)),
                        key=f"{k}_burnout",
                    )

                submitted = st.form_submit_button("Update Record", type="primary")

            if submitted:
                errors, warnings = validate_student(
                    name, age, programme, sleep, stress, burnout
                )

                if not errors:
                    if student_exists(database, name.strip(), age,
                                      programme, exclude_id=selected_id):
                        errors.append(
                            "Another student with the same name, age and "
                            "programme already exists."
                        )

                show_validation(errors, warnings)

                if not errors:
                    rows = update_student(
                        database, selected_id, name.strip(), age,
                        programme, sleep, stress, burnout,
                    )
                    if rows > 0:
                        st.success("✅ Student record updated successfully!")
                    else:
                        st.info("No changes were made (values are the same).")

    except Exception as e:
        st.error(f"Error updating record: {e}")


# =====================================================
# DELETE
# =====================================================

elif choice == "🗑️ Delete":

    st.header("🗑️ Delete Student Record")

    try:
        students = get_students(database)

        if students.empty:
            st.info("No student records available to delete.")
        else:
            labels = dict(zip(students["Student ID"], students["Name"]))

            selected_id = st.selectbox(
                "Select student to delete",
                students["Student ID"].tolist(),
                format_func=lambda i: f"ID {i} - {labels[i]}",
            )

            st.write("Selected student details:")
            show_table(students[students["Student ID"] == selected_id])

            st.warning("This action cannot be undone.")

            confirm = st.checkbox(
                "I confirm that I want to permanently delete this record.",
                key=f"confirm_{database}_{selected_id}",
            )

            if st.button("Delete Student", type="primary", disabled=not confirm):
                rows = delete_student(database, selected_id)

                if rows > 0:
                    flash(f"🗑️ Student ID {selected_id} deleted successfully.")
                else:
                    flash("Student record was not found.", "warning")
                st.rerun()

    except Exception as e:
        st.error(f"Error deleting record: {e}")


# =====================================================
# IMPORT CSV
# =====================================================

elif choice == "📥 Import CSV":

    st.header("📥 Import Students from CSV")

    st.write(
        "Upload a CSV with these columns: "
        "`name, age, programme, sleep_hr, stress_level, burnout_score`. "
        "Every row is validated before anything is saved."
    )

    template = pd.DataFrame(
        [["Asha Rao", 22, "MCA", 7.0, "Medium", 55]],
        columns=["name", "age", "programme", "sleep_hr",
                 "stress_level", "burnout_score"],
    )
    st.download_button(
        "⬇️ Download CSV template",
        template.to_csv(index=False).encode("utf-8"),
        file_name="students_template.csv",
        mime="text/csv",
    )

    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded is not None:
        try:
            data = pd.read_csv(uploaded)
            data.columns = [c.strip().lower() for c in data.columns]

            required = ["name", "age", "programme", "sleep_hr",
                        "stress_level", "burnout_score"]
            missing = [c for c in required if c not in data.columns]

            if missing:
                st.error(f"Missing column(s): {', '.join(missing)}")
            elif data.empty:
                st.info("The file has no rows.")
            else:
                valid_rows, problems = [], []

                for idx, row in data.iterrows():
                    line = idx + 2   # +1 for header, +1 for 1-based
                    try:
                        name = str(row["name"]).strip()
                        age = int(row["age"])
                        programme = str(row["programme"]).strip()
                        sleep = float(row["sleep_hr"])
                        stress = str(row["stress_level"]).strip().capitalize()
                        burnout = float(row["burnout_score"])
                    except (ValueError, TypeError):
                        problems.append(f"Line {line}: a numeric field is invalid or empty.")
                        continue

                    errors, _ = validate_student(
                        name, age, programme, sleep, stress, burnout
                    )
                    if errors:
                        problems.append(f"Line {line}: " + " ".join(errors))
                    else:
                        valid_rows.append(
                            (name, age, programme, sleep, stress, burnout)
                        )

                st.write(
                    f"**{len(valid_rows)}** valid row(s), "
                    f"**{len(problems)}** row(s) with problems."
                )

                if problems:
                    with st.expander("Show problems", expanded=True):
                        for msg in problems:
                            st.error(msg)

                if valid_rows:
                    preview = pd.DataFrame(valid_rows, columns=[
                        "Name", "Age", "Programme", "Sleep Hours",
                        "Stress Level", "Burnout Score",
                    ])
                    st.dataframe(preview, use_container_width=True,
                                 hide_index=True)

                    if st.button(f"Import {len(valid_rows)} valid row(s)",
                                 type="primary"):
                        try:
                            n = add_students_bulk(database, valid_rows)
                            flash(f"✅ Imported {n} student record(s) into {database}.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Import failed, nothing was saved: {e}")

        except Exception as e:
            st.error(f"Could not read the file: {e}")


# =====================================================
# FOOTER
# =====================================================

st.sidebar.markdown("---")
st.sidebar.caption("StudentWell | Database Management")
