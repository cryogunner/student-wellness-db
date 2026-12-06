# student_sqlite.py

import sqlite3

# Connect to the SQLite database
conn = sqlite3.connect("student_mental_health.db")
cursor = conn.cursor()


# Create the students table
def create_table():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            programme TEXT,
            sleep_hr REAL,
            stress_level TEXT,
            burnout_score REAL
        )
    """)
    conn.commit()


# CREATE: Add a student record
def add_student():
    try:
        name = input("Enter student name: ")
        age = int(input("Enter age: "))
        programme = input("Enter programme: ")
        sleep = float(input("Enter sleep hours: "))
        stress = input("Enter stress level (Low/Medium/High): ")
        burnout = float(input("Enter burnout score: "))

        cursor.execute("""
            INSERT INTO students
            (name, age, programme, sleep_hr, stress_level, burnout_score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, age, programme, sleep, stress, burnout))

        conn.commit()
        print("Student record added successfully!")

    except ValueError:
        conn.rollback()
        print("Invalid input. Please enter numbers where required.")
    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)


# READ: Display all student records
def view_students():
    try:
        cursor.execute("SELECT * FROM students")
        records = cursor.fetchall()

        if records:
            print("\n--- ALL STUDENT RECORDS ---")
            for row in records:
                print(row)
        else:
            print("No student records found.")

    except sqlite3.Error as e:
        print("Database error:", e)


# READ: Search students by programme
def search_student():
    try:
        programme = input("Enter programme to search: ")

        cursor.execute(
            "SELECT * FROM students WHERE programme = ?",
            (programme,)
        )

        records = cursor.fetchall()

        if records:
            print("\n--- SEARCH RESULTS ---")
            for row in records:
                print(row)
        else:
            print("No matching students found.")

    except sqlite3.Error as e:
        print("Database error:", e)


# UPDATE: Update a student's record using their ID
def update_student():
    try:
        student_id = int(input("Enter student ID to update: "))
        new_stress = input("Enter new stress level: ")
        new_burnout = float(input("Enter new burnout score: "))

        cursor.execute("""
            UPDATE students
            SET stress_level = ?, burnout_score = ?
            WHERE student_id = ?
        """, (new_stress, new_burnout, student_id))

        if cursor.rowcount > 0:
            conn.commit()
            print("Student record updated successfully!")
        else:
            conn.rollback()
            print("Student ID not found.")

    except ValueError:
        conn.rollback()
        print("Invalid input.")
    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)


# DELETE: Delete a student record using their ID
def delete_student():
    try:
        student_id = int(input("Enter student ID to delete: "))

        cursor.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )

        if cursor.rowcount > 0:
            conn.commit()
            print("Student record deleted successfully!")
        else:
            conn.rollback()
            print("Student ID not found.")

    except ValueError:
        conn.rollback()
        print("Please enter a valid student ID.")
    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)


# Main menu
def main():
    create_table()

    while True:
        print("\n===== STUDENT MENTAL HEALTH SYSTEM =====")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student by Programme")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            print("Exiting Student Mental Health System.")
            break
        else:
            print("Invalid choice. Please try again.")


# Run the program
try:
    main()
except sqlite3.Error as e:
    conn.rollback()
    print("Database error:", e)
finally:
    cursor.close()
    conn.close()
    print("SQLite database connection closed.")
