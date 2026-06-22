import mysql.connector
from config import DB_CONFIG
import datetime

def log_fix(msg):
    with open("db_fix_result.log", "a") as f:
        f.write(f"{datetime.datetime.now()}: {msg}\n")

def robust_fix():
    log_fix("Starting robust fix...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Ensure teachers table has all realistic columns
        cols_to_add = [
            ("grade", "VARCHAR(50) DEFAULT 'General'"),
            ("subject", "VARCHAR(100) DEFAULT 'All'"),
            ("profile_picture", "VARCHAR(500)"),
            ("hire_date", "DATE"),
            ("date_of_birth", "DATE"),
            ("gender", "ENUM('Male', 'Female', 'Other') DEFAULT 'Male'"),
            ("department", "VARCHAR(100)"),
            ("qualification", "VARCHAR(200)"),
            ("specialization", "VARCHAR(200)"),
            ("address", "TEXT"),
            ("city", "VARCHAR(100)"),
            ("state", "VARCHAR(100)"),
            ("postal_code", "VARCHAR(20)")
        ]
        
        cursor.execute("SHOW COLUMNS FROM teachers")
        existing = [c[0] for c in cursor.fetchall()]
        
        for col, definition in cols_to_add:
            if col not in existing:
                try:
                    cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col} {definition}")
                    log_fix(f"Added column: {col}")
                except Exception as e:
                    log_fix(f"Failed to add {col}: {e}")
        
        conn.commit()
        log_fix("Fix Success")
        cursor.close()
        conn.close()
    except Exception as e:
        log_fix(f"Critical Error: {e}")

if __name__ == '__main__':
    robust_fix()
