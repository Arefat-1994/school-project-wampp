
import mysql.connector
from config import DB_CONFIG

def check_reg_schema():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("DESCRIBE student_registrations")
        columns = [row[0] for row in cursor.fetchall()]
        print(f"Columns in student_registrations: {columns}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    check_reg_schema()
