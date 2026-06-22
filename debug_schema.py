
import mysql.connector
from config import DB_CONFIG

def check_schema():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("SHOW COLUMNS FROM applications")
        cols = cursor.fetchall()
        print(f"Total columns: {len(cols)}")
        for i, col in enumerate(cols):
            print(f"{i}: {col[0]}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn.is_connected():
            conn.close()

if __name__ == "__main__":
    check_schema()
