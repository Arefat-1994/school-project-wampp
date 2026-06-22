import mysql.connector
from config import DB_CONFIG

def verify_all():
    print("📋 Starting Comprehensive Verification...")
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Check registration_settings schema
        print("🔍 Checking 'registration_settings'...")
        cursor.execute("DESCRIBE registration_settings")
        cols = {c[0]: c[1] for c in cursor.fetchall()}
        required = ['academic_year', 'semester', 'registration_status']
        for r in required:
            if r in cols:
                print(f"  ✅ Column '{r}' exists.")
            else:
                print(f"  ❌ Column '{r}' MISSING!")

        # 2. Check result tables
        print("🔍 Checking 'result_grade_4' (test case)...")
        try:
            cursor.execute("DESCRIBE result_grade_4")
            res_cols = {c[0]: c[1] for c in cursor.fetchall()}
            if 'student_id' in res_cols and 'semester' in res_cols:
                print("  ✅ result_grade_4 is aligned.")
            else:
                print("  ❌ result_grade_4 schema is INCOMPLETE!")
        except:
             print("  ❌ result_grade_4 table MISSING!")

        # 3. Check subject tables
        print("🔍 Checking 'grade_4' subject table...")
        try:
            cursor.execute("SELECT 1 FROM `grade_4` LIMIT 1")
            print("  ✅ Table `grade_4` exists and name is queryable.")
        except mysql.connector.Error as err:
            print(f"  ❌ Error querying `grade_4`: {err}")

        print("\n✅ Verification script complete. If all checks passed green, the system is robust.")

    except Exception as e:
        print(f"❌ Verification failed: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    verify_all()
