from utils import execute_query
import mysql.connector
from config import DB_CONFIG

def diagnostic():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("=== DATABASE TABLES ===")
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        print(tables)
        
        print("\n=== result_grade_1 SCHEMA ===")
        cursor.execute("DESCRIBE result_grade_1")
        for col in cursor.fetchall():
            print(col)
            
        print("\n=== student_registrations SCHEMA ===")
        cursor.execute("DESCRIBE student_registrations")
        for col in cursor.fetchall():
            print(col)

        print("\n=== result_grade_1 SAMPLE DATA ===")
        cursor.execute("SELECT * FROM result_grade_1 LIMIT 5")
        rows = cursor.fetchall()
        for r in rows:
            print(r)
            
        print("\n=== student_registrations SAMPLE DATA ===")
        cursor.execute("SELECT registration_id, student_id, first_name, last_name, grade_level, semester FROM student_registrations LIMIT 5")
        rows = cursor.fetchall()
        for r in rows:
            print(r)

        print("\n=== families SAMPLE DATA ===")
        cursor.execute("SELECT id, guardian_name, guardian_phone FROM families LIMIT 5")
        rows = cursor.fetchall()
        for r in rows:
            print(r)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    diagnostic()
