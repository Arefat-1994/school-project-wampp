import mysql.connector
from config import DB_CONFIG

def inspect():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        for table in ['student_registrations', 'teachers', 'students', 'families']:
            print(f"\n--- {table} ---")
            cursor.execute(f"DESCRIBE {table}")
            for row in cursor.fetchall():
                print(row)
        cursor.close()
        conn.close()
    except Exception as e:
        print(e)

if __name__ == '__main__':
    inspect()
