import mysql.connector
from config import DB_CONFIG

def fix_teacher_table():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("Standardizing 'teacher' table...")

    # 1. Rename 'teachers' to 'teacher' if it exists and 'teacher' does not
    try:
        cursor.execute("SHOW TABLES LIKE 'teachers'")
        if cursor.fetchone():
            print("Found 'teachers' table. Renaming to 'teacher'...")
            try:
                cursor.execute("RENAME TABLE teachers TO teacher")
            except Exception as e:
                print(f"Rename failed (maybe 'teacher' valid?): {e}")
    except Exception as e:
        print(e)
        
    # 2. Ensure 'teacher' table exists with correct columns
    # We will use ALTER TABLE to ensuring columns exist
    
    # Check if 'teacher' exists now
    cursor.execute("SHOW TABLES LIKE 'teacher'")
    if not cursor.fetchone():
        print("Creating 'teacher' table from scratch...")
        cursor.execute("""
            CREATE TABLE teacher (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                teacher_id VARCHAR(20) UNIQUE NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                date_of_birth DATE,
                gender ENUM('Male','Female') NOT NULL,
                email VARCHAR(100) UNIQUE,
                phone VARCHAR(20),
                grade VARCHAR(20) NOT NULL,
                subject VARCHAR(100) NOT NULL,
                profile_picture VARCHAR(255),
                hire_date DATE,
                status ENUM('Active','Inactive') DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    else:
        print("Table 'teacher' exists. verifying columns...")
        # Get existing columns
        cursor.execute("SHOW COLUMNS FROM teacher")
        existing = [row[0] for row in cursor.fetchall()]
        
        updates = [
            ("grade", "VARCHAR(20) NOT NULL DEFAULT 'General'"),
            ("subject", "VARCHAR(100) NOT NULL DEFAULT 'All'"),
            ("profile_picture", "VARCHAR(255)"),
            ("hire_date", "DATE"),
            ("date_of_birth", "DATE"),
            ("gender", "ENUM('Male','Female') NOT NULL DEFAULT 'Male'"),
            ("department", "VARCHAR(100)") # User schema didn't have department but code uses it. Keeping it optionally or removing?
            # User schema explicitly: id, user_id, teacher_id, first_name, last_name, dob, gender, email, phone, grade, subject, profile, hire_date, status.
            # I will Add missing ones.
        ]
        
        for col, definition in updates:
            if col not in existing:
                print(f"Adding column {col}...")
                try:
                    cursor.execute(f"ALTER TABLE teacher ADD COLUMN {col} {definition}")
                except Exception as e:
                    print(f"Failed to add {col}: {e}")
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Fix Complete.")

if __name__ == "__main__":
    fix_teacher_table()
