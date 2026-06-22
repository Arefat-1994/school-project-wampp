import mysql.connector
from config import DB_CONFIG

def fix_missing_columns():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("Checking 'teachers' table...")
        cursor.execute("SHOW COLUMNS FROM teachers")
        columns = [col[0] for col in cursor.fetchall()]
        print(f"Current columns: {columns}")
        
        needed = [
            ("grade", "VARCHAR(50) DEFAULT 'General'"),
            ("subject", "VARCHAR(100) DEFAULT 'All'"),
            ("profile_picture", "VARCHAR(500)"),
            ("hire_date", "DATE"),
            ("date_of_birth", "DATE"),
            ("gender", "ENUM('Male', 'Female', 'Other') DEFAULT 'Male'"),
            ("department", "VARCHAR(100)"),
            ("qualification", "VARCHAR(200)"),
            ("specialization", "VARCHAR(200)")
        ]
        
        for col, definition in needed:
            if col not in columns:
                print(f"Adding column '{col}'...")
                cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col} {definition}")
        
        conn.commit()
        print("Schema fix complete!")
        
        # Verify
        cursor.execute("SHOW COLUMNS FROM teachers")
        final_cols = [col[0] for col in cursor.fetchall()]
        print(f"Final columns: {final_cols}")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    fix_missing_columns()
