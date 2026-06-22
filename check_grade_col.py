import mysql.connector
from config import DB_CONFIG

def check_columns():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("--- student_registrations ---")
        try:
            cursor.execute("DESCRIBE student_registrations")
            for c in cursor.fetchall():
                print(c[0])
        except Exception as e:
            print(e)

        print("\n--- results ---")
        try:
            cursor.execute("DESCRIBE results")
            for c in cursor.fetchall():
                print(c[0])
        except Exception as e:
            print(e)
            
        conn.close()
    except Exception as e:
        print(e)

if __name__ == "__main__":
    check_columns()
