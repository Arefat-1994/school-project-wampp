import mysql.connector
from config import DB_CONFIG

def diagnostic():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        print(f"Tables: {tables}")
        
        for table in tables:
            print(f"\n--- {table} ---")
            cursor.execute(f"DESCRIBE {table}")
            cols = cursor.fetchall()
            for col in cols:
                print(col)
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    diagnostic()
