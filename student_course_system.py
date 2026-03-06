import mysql.connector
from mysql.connector import Error

# ── database connection ───────────────────────────────────────────────────────

def get_connection():
    return mysql.connector.connect(
        host     = "localhost",
        user     = "root",
        password = "MyPass@123",
        database = "school_db"
    )

# ── helpers ───────────────────────────────────────────────────────────────────

def list_students(cursor):
    cursor.execute("SELECT student_id, name, email FROM students ORDER BY student_id")
    rows = cursor.fetchall()
    if not rows:
        print("  (no students yet)")
    else:
        print(f"  {'ID':<5} {'Name':<25} Email")
        print("  " + "-"*55)
        for r in rows:
            print(f"  {r[0]:<5} {r[1]:<25} {r[2]}")
    return rows

def list_courses(cursor):
    cursor.execute("SELECT course_id, course_name, course_day, course_time FROM courses ORDER BY course_id")
    rows = cursor.fetchall()
    if not rows:
        print("  (no courses yet)")
    else:
        print(f"  {'ID':<5} {'Course':<25} {'Day':<12} Time")
        print("  " + "-"*55)
        for r in rows:
            print(f"  {r[0]:<5} {r[1]:<25} {r[2]:<12} {r[3]}")
    return rows

# ── feature functions ─────────────────────────────────────────────────────────

def add_student():
    name  = input("  Student name  : ").strip()
    email = input("  Student email : ").strip()
    if not name or not email:
        print("  [error] Name and email are required.")
        return
    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (name, email) VALUES (%s, %s)",
            (name, email)
        )
        conn.commit()
        print(f"  Student '{name}' added (ID {cursor.lastrowid}).")
    except Error as e:
        if e.errno == 1062:
            print(f"  [error] Email '{email}' already exists.")
        else:
            print(f"  [error] {e}")
    finally:
        cursor.close()
        conn.close()

def add_course():
    name = input("  Course name        : ").strip()
    day  = input("  Day (e.g. Monday)  : ").strip()
    time = input("  Time (e.g. 10:00 AM): ").strip()
    if not name or not day or not time:
        print("  [error] All fields are required.")
        return
    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO courses (course_name, course_day, course_time) VALUES (%s, %s, %s)",
            (name, day, time)
        )
        conn.commit()
        print(f"  Course '{name}' ({day} {time}) created (ID {cursor.lastrowid}).")
    except Error as e:
        print(f"  [error] {e}")
    finally:
        cursor.close()
        conn.close()

def enroll_student():
    conn   = get_connection()
    cursor = conn.cursor()
    print("\n  -- Students --")
    students = list_students(cursor)
    print("\n  -- Courses --")
    courses  = list_courses(cursor)
    cursor.close()
    conn.close()

    if not students or not courses:
        print("  [error] Need at least one student and one course first.")
        return

    sid = input("\n  Student ID to enroll   : ").strip()
    cid = input("  Course ID to enroll in : ").strip()

    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)",
            (sid, cid)
        )
        conn.commit()
        cursor.execute(
            "SELECT s.name, c.course_name FROM students s, courses c "
            "WHERE s.student_id=%s AND c.course_id=%s",
            (sid, cid)
        )
        row = cursor.fetchone()
        if row:
            print(f"  Enrolled '{row[0]}' in '{row[1]}'.")
    except Error as e:
        if e.errno == 1062:
            print("  [error] Student is already enrolled in that course.")
        elif e.errno == 1452:
            print("  [error] Invalid student ID or course ID.")
        else:
            print(f"  [error] {e}")
    finally:
        cursor.close()
        conn.close()

def students_in_course():
    conn   = get_connection()
    cursor = conn.cursor()
    print("\n  -- Courses --")
    courses = list_courses(cursor)
    cursor.close()
    conn.close()

    if not courses:
        return

    cid    = input("\n  Course ID : ").strip()
    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.student_id, s.name, s.email
        FROM   students s
        JOIN   enrollments e ON s.student_id = e.student_id
        WHERE  e.course_id = %s
        ORDER  BY s.name
    """, (cid,))
    rows = cursor.fetchall()

    cursor.execute("SELECT course_name FROM courses WHERE course_id = %s", (cid,))
    course = cursor.fetchone()
    cursor.close()
    conn.close()

    label = course[0] if course else f"Course {cid}"
    print(f"\n  Students enrolled in '{label}':")
    if not rows:
        print("  (none)")
    else:
        print(f"  {'ID':<5} {'Name':<25} Email")
        print("  " + "-"*55)
        for r in rows:
            print(f"  {r[0]:<5} {r[1]:<25} {r[2]}")

def courses_for_student():
    conn   = get_connection()
    cursor = conn.cursor()
    print("\n  -- Students --")
    students = list_students(cursor)
    cursor.close()
    conn.close()

    if not students:
        return

    sid    = input("\n  Student ID : ").strip()
    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT c.course_id, c.course_name, c.course_day, c.course_time
        FROM   courses c
        JOIN   enrollments e ON c.course_id = e.course_id
        WHERE  e.student_id = %s
        ORDER  BY c.course_day, c.course_time
    """, (sid,))
    rows = cursor.fetchall()

    cursor.execute("SELECT name FROM students WHERE student_id = %s", (sid,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()

    label = student[0] if student else f"Student {sid}"
    print(f"\n  Courses for '{label}':")
    if not rows:
        print("  (none)")
    else:
        print(f"  {'ID':<5} {'Course':<25} {'Day':<12} Time")
        print("  " + "-"*55)
        for r in rows:
            print(f"  {r[0]:<5} {r[1]:<25} {r[2]:<12} {r[3]}")

def student_schedule_by_day():
    conn   = get_connection()
    cursor = conn.cursor()
    print("\n  -- Students --")
    students = list_students(cursor)
    cursor.close()
    conn.close()

    if not students:
        return

    sid    = input("\n  Student ID        : ").strip()
    day    = input("  Day (e.g. Monday) : ").strip()

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT c.course_name, c.course_time
        FROM   courses c
        JOIN   enrollments e ON c.course_id = e.course_id
        WHERE  e.student_id = %s
          AND  LOWER(c.course_day) = LOWER(%s)
        ORDER  BY c.course_time
    """, (sid, day))
    rows = cursor.fetchall()

    cursor.execute("SELECT name FROM students WHERE student_id = %s", (sid,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()

    label = student[0] if student else f"Student {sid}"
    print(f"\n  Schedule for '{label}' on {day}:")
    if not rows:
        print("  (no classes that day)")
    else:
        print(f"  {'Course':<30} Time")
        print("  " + "-"*45)
        for r in rows:
            print(f"  {r[0]:<30} {r[1]}")

# ── main loop ─────────────────────────────────────────────────────────────────

MENU = """
╔══════════════════════════════════════╗
║   Student Course Scheduling System   ║
╠══════════════════════════════════════╣
║  1  Add new student                  ║
║  2  Add new course                   ║
║  3  Enroll student in course         ║
║  4  Show students in a course        ║
║  5  Show courses for a student       ║
║  6  Student schedule for a day       ║
║  7  List all students                ║
║  8  List all courses                 ║
║  9  Exit                             ║
╚══════════════════════════════════════╝"""

def main():
    try:
        conn = get_connection()
        conn.close()
        print("  Connected to MySQL: school_db")
    except Error as e:
        print(f"\n  [FATAL] Cannot connect to MySQL: {e}")
        print("  Make sure MySQL is running and you ran setup_db.sql in Workbench.")
        return

    while True:
        print(MENU)
        choice = input("  Choice: ").strip()

        if   choice == "1": add_student()
        elif choice == "2": add_course()
        elif choice == "3": enroll_student()
        elif choice == "4": students_in_course()
        elif choice == "5": courses_for_student()
        elif choice == "6": student_schedule_by_day()
        elif choice == "7":
            conn   = get_connection()
            cursor = conn.cursor()
            print()
            list_students(cursor)
            cursor.close()
            conn.close()
        elif choice == "8":
            conn   = get_connection()
            cursor = conn.cursor()
            print()
            list_courses(cursor)
            cursor.close()
            conn.close()
        elif choice == "9":
            print("  Goodbye!")
            break
        else:
            print("  [error] Invalid choice.")

if __name__ == "__main__":
    main()
