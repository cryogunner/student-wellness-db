StudentWell: Student Mental Health Database Management System

A web application built with Python Streamlit and the Python DB-API that performs Create, Read, Update and Delete (CRUD) operations on student mental-health records. The same application works with both a SQLite and a MySQL database, selectable from the sidebar.

Live app:  https://github.com/cryogunner/student-wellness-db.git
 Repository: https://github.com/cryogunner/student-wellness-db.git
 
Features

Two databases, one interface: switch between SQLite and MySQL from the sidebar
Create: validated form (name format, ranges, duplicate detection, soft warnings)
Read: interactive table with search by name or ID, filters (programme, stress level, burnout range), sorting, and CSV download
Update: select a student, edit the pre-filled form, confirm the change
Delete: select a student and tick a confirmation box before deleting
Dashboard: summary metrics, charts, and a list of students at high burnout risk
Import CSV: bulk-add students; every row is validated and the import is all-or-nothing
Safe database access: parameterized queries, commit() / rollback(), and connections and cursors always closed

Project structure

studentwell/
├── app.py                      # Streamlit web application (main file)
├── student_sqlite.py           # Previous lab: SQLite command-line CRUD
├── student_mysql.py            # Previous lab: MySQL command-line CRUD
├── student_mental_health.db    # SQLite database
├── schema.sql                  # MySQL database, user and table setup
├── requirements.txt            # Python dependencies
├── README.md
└── screenshots/                # CRUD operation screenshots

Database schema
Both databases use the same students table.
Column
SQLite type
MySQL type
student_id
INTEGER PRIMARY KEY AUTOINCREMENT
INT AUTO_INCREMENT PRIMARY KEY
name
TEXT NOT NULL
VARCHAR(100) NOT NULL
age
INTEGER
INT
programme
TEXT
VARCHAR(50)
sleep_hr
REAL
FLOAT
stress_level
TEXT
VARCHAR(20)
burnout_score
REAL
FLOAT

Prerequisites

Python 3.9 or newer
MySQL Server 8.x (only needed to use the MySQL option)

Setup

1. Get the code
git clone <REPO_URL>
cd studentwell
2. (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
3. Install dependencies
pip install -r requirements.txt
4. SQLite setup
Nothing to do. student_mental_health.db is included, and the app creates the students table automatically if it is missing. Keep the file in the same folder as app.py.
5. MySQL setup
Make sure the MySQL server is running, then create the database, user and table:
mysql -u root -p < schema.sql
This creates:
database student_mental_health_db
user studentuser with password studentpass
the students table (with a few optional sample rows)
To use different credentials, set environment variables before starting the app:
Variable
Default
MYSQL_HOST
localhost
MYSQL_USER
studentuser
MYSQL_PASSWORD
studentpass
MYSQL_DATABASE
student_mental_health_db

Running the application

streamlit run app.py
Streamlit opens the app in your browser, usually at http://localhost:8501.

How to use

Choose SQLite or MySQL in the sidebar (the status shows whether it connected).
Pick a page from Navigation:
 Dashboard: overview and charts
 Create: fill in the form and click Add Student
 Read: search, filter, sort and download records
 Update: select a student, edit the details and click Update Record
 Delete: select a student, tick the confirmation box and click Delete Student
 Import CSV: upload a CSV (a template is available on the page)
The two databases are independent, so records added to one do not appear in the other.
Validation rules
Field
Rule
Name
Required, 2 to 100 characters, letters/spaces/./-/' only
Age
15 to 60
Programme
Required, up to 50 characters (type a value if "Other" is chosen)
Sleep hours
0 to 24 (warning below 4 or above 12)
Stress level
Low, Medium or High
Burnout score
0 to 100
Duplicates
Same name + age + programme is rejected

Warnings (for example, "Low" stress with a very high burnout score) alert the user but do not block saving.
Deployment note
The app can be deployed on Streamlit Community Cloud. SQLite works there directly. MySQL needs a database reachable from the internet; add its credentials as secrets/environment variables (MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE). Without that, the cloud version supports SQLite only.
Technologies
Python, Streamlit, Python DB-API (sqlite3, mysql-connector-python), pandas


