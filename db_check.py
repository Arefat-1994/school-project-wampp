import mysql.connector
from config import DB_CONFIG
import os

def check():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute('SHOW TABLES')
        tables = cursor.fetchall()
        with open('detected_tables.txt', 'w') as f:
            for table in tables:
                f.write(f"{table[0]}\n")
        print("Success")
    except Exception as e:
        with open('detected_tables.txt', 'w') as f:
            f.write(f"Error: {str(e)}")
        print(f"Error: {e}")

if __name__ == '__main__':
    check()
