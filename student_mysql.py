# student_mysql.py

import mysql.connector
from mysql.connector import Error

# Establish database connection
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="studentuser",
        password="studentpass",
        database="student_mental_health_db"
    )

    cursor = conn.cursor()
    print("Connected to MySQL database successfully!")

except Error as e:
    print("Connection error:", e)
    raise SystemExit


# Create the students table
def create_table():
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT,
                programme VARCHAR(50),
                sleep_hr FLOAT,
                stress_level VARCHAR(20),
                burnout_score FLOAT
            )
        """)
        conn.commit()
        print("Students table is ready.")

    except Error as e:
        conn.rollback()
        print("Database error:", e)


# CREATE: Add a student record
def add_student():
    try:
        name = input("Enter student name: ")
        age = int(input("Enter age: "))
        programme = input("Enter programme: ")
        sleep = float(input("Enter sleep hours: "))
        stress = input("Enter stress level (Low/Medium/High): ")
        burnout = float(input("Enter burnout score: "))

        query = """
            INSERT INTO students
            (name, age, programme, sleep_hr, stress_level, burnout_score)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (name, age, programme, sleep, stress, burnout)

        cursor.execute(query, values)
        conn.commit()

        print("Student record added successfully!")

    except ValueError:
        conn.rollback()
        print("Invalid input. Please enter numbers where required.")
    except Error as e:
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

    except Error as e:
        print("Database error:", e)


# READ: Search students by programme
def search_student():
    try:
        programme = input("Enter programme to search: ")

        cursor.execute(
            "SELECT * FROM students WHERE programme = %s",
            (programme,)
        )

        records = cursor.fetchall()

        if records:
            print("\n--- SEARCH RESULTS ---")
            for row in records:
                print(row)
        else:
            print("No matching students found.")

    except Error as e:
        print("Database error:", e)


# UPDATE: Update a student's record using their ID
def update_student():
    try:
        student_id = int(input("Enter student ID to update: "))
        new_stress = input("Enter new stress level: ")
        new_burnout = float(input("Enter new burnout score: "))

        cursor.execute("""
            UPDATE students
            SET stress_level = %s, burnout_score = %s
            WHERE student_id = %s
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
    except Error as e:
        conn.rollback()
        print("Database error:", e)


# DELETE: Delete a student record using their ID
def delete_student():
    try:
        student_id = int(input("Enter student ID to delete: "))

        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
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
    except Error as e:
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
except Error as e:
    conn.rollback()
    print("Database error:", e)
finally:
    cursor.close()
    conn.close()
    print("MySQL database connection closed.")
