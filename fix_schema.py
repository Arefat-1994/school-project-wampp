
import mysql.connector
from config import DB_CONFIG

def fix_schema():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("Checking student_registrations table...")
        
        # Check if academic_year column exists
        cursor.execute("DESCRIBE student_registrations")
        columns = [column[0] for column in cursor.fetchall()]
        
        if 'academic_year' not in columns:
            print("Column 'academic_year' missing. Adding it...")
            cursor.execute("ALTER TABLE student_registrations ADD COLUMN academic_year VARCHAR(20) NOT NULL DEFAULT '2025/2026'")
            conn.commit()
            print("Column added successfully.")
        else:
            print("Column 'academic_year' already exists.")
            
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_schema()
