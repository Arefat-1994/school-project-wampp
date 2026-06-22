
import mysql.connector
from config import DB_CONFIG
from datetime import datetime

def verify():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 1. Check if locked_at column exists
    print("Checking locked_at column...")
    cursor.execute("SHOW COLUMNS FROM families LIKE 'locked_at'")
    if cursor.fetchone():
        print("✅ locked_at column exists.")
    else:
        print("❌ locked_at column MISSING.")
        
    # 2. Test student linking query logic
    print("Testing student linking query logic...")
    guardian_test_name = "Verification_Test_Guardian"
    
    # Insert a dummy application if none exists
    cursor.execute("DELETE FROM applications WHERE guardian_name = %s", (guardian_test_name,))
    cursor.execute("""
        INSERT INTO applications (student_id, first_name, last_name, guardian_name, selected_grade)
        VALUES (%s, %s, %s, %s, %s)
    """, ("STD_TEST_001", "Verify", "Student", guardian_test_name, "Grade 1"))
    
    # Run the linking query used in family_profile.py
    query = """
        SELECT first_name, last_name, student_id, selected_grade 
        FROM applications 
        WHERE guardian_name LIKE %s
        UNION
        SELECT first_name, last_name, student_id, grade_level 
        FROM student_registrations 
        WHERE student_id IN (SELECT student_id FROM applications WHERE guardian_name LIKE %s)
    """
    cursor.execute(query, (f"%{guardian_test_name}%", f"%{guardian_test_name}%"))
    results = cursor.fetchall()
    
    if len(results) > 0:
        print(f"✅ Student linking query works. Found {len(results)} students.")
        for r in results:
            print(f"   -> {r[0]} {r[1]} ({r[2]}) - {r[3]}")
    else:
        print("❌ Student linking query failed to find the test student.")

    # Cleanup test data
    cursor.execute("DELETE FROM applications WHERE guardian_name = %s", (guardian_test_name,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    try:
        verify()
    except Exception as e:
        print(f"Error during verification: {e}")
