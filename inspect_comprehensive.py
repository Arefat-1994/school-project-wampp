import mysql.connector
from config import DB_CONFIG

def inspect_comprehensive():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        tables = ['applications', 'announcements', 'families', 'students', 'student_family', 'results']
        
        for table in tables:
            print(f"\n--- {table} ---")
            try:
                cursor.execute(f"DESCRIBE {table}")
                for row in cursor.fetchall():
                    print(row)
            except mysql.connector.Error as err:
                print(f"Error describing {table}: {err}")
                
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == '__main__':
    import sys
    with open('inspection_results.txt', 'w') as f:
        sys.stdout = f
        inspect_comprehensive()
