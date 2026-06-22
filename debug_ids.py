from utils import execute_query
import mysql.connector
from config import DB_CONFIG

def debug():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("--- student_registrations ---")
        cursor.execute("DESCRIBE student_registrations")
        for col in cursor.fetchall():
            print(col)
            
        print("\n--- result_grade_1 ---")
        cursor.execute("DESCRIBE result_grade_1")
        for col in cursor.fetchall():
            print(col)
            
        print("\n--- Sample student_registrations ---")
        cursor.execute("SELECT student_id, first_name, last_name FROM student_registrations LIMIT 5")
        for row in cursor.fetchall():
            print(row)
            
        print("\n--- Sample result_grade_1 ---")
        cursor.execute("SELECT student_id, total, subject_name FROM result_grade_1 LIMIT 5")
        for row in cursor.fetchall():
            print(row)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug()
