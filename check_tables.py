import mysql.connector
from config import DB_CONFIG

def check_tables():
    print("Checking tables...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        tables_to_check = ['grade_1', 'student_registrations', 'registration_settings']
        missing = []
        
        for table in tables_to_check:
            try:
                cursor.execute(f"SELECT 1 FROM {table} LIMIT 1")
                print(f"Table '{table}' exists.")
                cursor.fetchall() # clear results
            except mysql.connector.Error as err:
                if err.errno == 1146: # Table doesn't exist
                    print(f"Table '{table}' DOES NOT EXIST.")
                    missing.append(table)
                else:
                    print(f"Error checking '{table}': {err}")
                    
        if not missing:
            print("All checked tables exist.")
        else:
            print(f"Missing tables: {missing}")
            
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    check_tables()
