import mysql.connector
from config import DB_CONFIG

def check():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SHOW COLUMNS FROM teachers")
        cols = [c[0] for c in cursor.fetchall()]
        print(f"Columns: {cols}")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check()
