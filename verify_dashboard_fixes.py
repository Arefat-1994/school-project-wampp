import mysql.connector
from config import DB_CONFIG

def reset_and_verify():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("\n--- Verifying Database Schema ---")
    
    # Check Announcements
    try:
        cursor.execute("DESCRIBE announcements")
        cols = [c[0] for c in cursor.fetchall()]
        print(f"\nAnnouncements Columns: {cols}")
        expected = ['id', 'created_by', 'title', 'content', 'target_role', 'priority', 'is_active', 'start_date', 'end_date', 'created_at']
        missing = [c for c in expected if c not in cols]
        if missing:
            print(f"❌ Missing columns in announcements: {missing}")
        else:
            print("✅ Announcements table validation passed.")
            
    except Exception as e:
        print(f"❌ Error checking announcements: {e}")

    # Check Result Tables
    try:
        # Check one result table, e.g., result_grade_1. Create if not exists for test
        cursor.execute("CREATE TABLE IF NOT EXISTS result_grade_1 (result_id INT AUTO_INCREMENT PRIMARY KEY)")
        
        # Ensure result_grade_1 has columns from earlier fix
        cursor.execute("DESCRIBE result_grade_1")
        cols = [c[0] for c in cursor.fetchall()]
        if 'inserted_by' in cols:
            print(f"✅ 'inserted_by' column present in result_grade_1")
        else:
            print(f"❌ 'inserted_by' MISSING in result_grade_1. Attempting fix...")
            cursor.execute("ALTER TABLE result_grade_1 ADD COLUMN inserted_by INT")
            print("   -> Added 'inserted_by'.")
            
        if 'result_date' in cols:
            print(f"✅ 'result_date' column present in result_grade_1")
        else:
             print(f"❌ 'result_date' MISSING. Attempting fix...")
             cursor.execute("ALTER TABLE result_grade_1 ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
             
    except Exception as e:
        print(f"❌ Error checking result tables: {e}")

    conn.close()
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    reset_and_verify()
