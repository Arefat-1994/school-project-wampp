import mysql.connector
from config import DB_CONFIG

def debug_grades():
    print("Inspecting applications table...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check what grades are actually stored
        cursor.execute("SELECT id, first_name, selected_grade FROM applications LIMIT 10")
        rows = cursor.fetchall()
        
        print(f"Found {len(rows)} applications:")
        for row in rows:
            print(f"ID: {row[0]}, Name: {row[1]}, Grade: '{row[2]}'")
            
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    debug_grades()
