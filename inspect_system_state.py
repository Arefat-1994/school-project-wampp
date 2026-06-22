
import mysql.connector
from config import DB_CONFIG, ACADEMIC_YEAR

def diagnostic():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print(f"--- ACADEMIC YEAR: {ACADEMIC_YEAR} ---")
        
        # 1. Check registration settings
        print("\n--- REGISTRATION SETTINGS ---")
        cursor.execute("SELECT academic_year, semester, registration_status FROM registration_settings")
        settings = cursor.fetchall()
        for s in settings:
            print(f"Year: {s[0]}, Sem: {s[1]}, Status: {s[2]}")
            
        # 2. Check student applications
        print("\n--- RECENT APPLICATIONS ---")
        cursor.execute("SELECT id, student_id, first_name, last_name, application_status, selected_grade FROM applications ORDER BY id DESC LIMIT 5")
        apps = cursor.fetchall()
        for a in apps:
            print(f"ID: {a[0]}, StudentID: {a[1]}, Name: {a[2]} {a[3]}, Status: {a[4]}, Grade: {a[5]}")
            
        # 3. Check student registrations
        print("\n--- STUDENT REGISTRATIONS ---")
        cursor.execute("SELECT application_id, student_id, first_name, grade_level, academic_year, semester FROM student_registrations ORDER BY academic_year DESC LIMIT 5")
        regs = cursor.fetchall()
        for r in regs:
            print(f"AppID: {r[0]}, Sid: {r[1]}, Name: {r[2]}, Grade: {r[3]}, Year: {r[4]}, Sem: {r[5]}")
            
        # 4. Check for result tables and some data
        print("\n--- RESULT TABLES ---")
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        tables = cursor.fetchall()
        for (table_name,) in tables:
            cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
            count = cursor.fetchone()[0]
            if count > 0:
                print(f"Table: {table_name}, Count: {count}")
                cursor.execute(f"SELECT student_id, subject_name, academic_year, semester, total FROM `{table_name}` LIMIT 2")
                data = cursor.fetchall()
                for d in data:
                    print(f"  -> Sid: {d[0]}, Sub: {d[1]}, Year: {d[2]}, Sem: {d[3]}, Total: {d[4]}")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    diagnostic()
