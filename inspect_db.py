import mysql.connector
from config import DB_CONFIG

def inspect():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    tables = ['registration_settings', 'student_registrations', 'result_grade_1']
    
    with open('db_inspection_results.txt', 'w') as f:
        for table in tables:
            f.write(f"--- Schema for {table} ---\n")
            try:
                cursor.execute(f"DESCRIBE {table}")
                cols = cursor.fetchall()
                for col in cols:
                    f.write(f"{col}\n")
            except Exception as e:
                f.write(f"Error describing {table}: {e}\n")
            f.write("\n")
            
    cursor.close()
    conn.close()
    print("Inspection complete. See db_inspection_results.txt")

if __name__ == "__main__":
    inspect()
