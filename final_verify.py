import mysql.connector
from config import DB_CONFIG
from utils import verify_password, hash_password

def verify():
    print("Final Verification...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Hashing Check
        test_pass = "testing123"
        hashed = hash_password(test_pass)
        if verify_password(test_pass, hashed):
            print("[OK] Password hashing/verification logic works.")
        else:
            print("[FAIL] Password hashing/verification logic FAILED.")

        # 2. Table Name Check
        cursor.execute("SHOW TABLES LIKE 'teachers'")
        if cursor.fetchone():
            print("[OK] 'teachers' table exists.")
        else:
            print("[FAIL] 'teachers' table MISSING.")

        # 3. Result Tables Check
        cursor.execute("SHOW TABLES LIKE 'result_grade_1'")
        if cursor.fetchone():
            print("[OK] 'result_grade_1' table exists.")
        else:
            print("[FAIL] 'result_grade_1' table MISSING.")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == '__main__':
    verify()
