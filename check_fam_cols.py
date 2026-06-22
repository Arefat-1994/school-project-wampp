
import mysql.connector
from config import DB_CONFIG

def check_fam():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("DESCRIBE families")
    cols = cursor.fetchall()
    for col in cols:
        print(col)
    conn.close()

if __name__ == "__main__":
    try:
        check_fam()
    except Exception as e:
        print(f"Error: {e}")
