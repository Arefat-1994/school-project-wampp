
import mysql.connector
from config import DB_CONFIG

def fix_schema():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("SHOW COLUMNS FROM applications LIKE 'is_registered'")
        if not cursor.fetchone():
            print("Column 'is_registered' missing. Adding it...")
            cursor.execute("ALTER TABLE applications ADD COLUMN is_registered BOOLEAN DEFAULT FALSE")
            conn.commit()
            print("Column added successfully.")
        else:
            print("Column 'is_registered' already exists.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_schema()
