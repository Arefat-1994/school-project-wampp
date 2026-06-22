import mysql.connector
from config import DB_CONFIG
from utils import hash_password
import sys

def migrate():
    print("Starting final database standardization...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # 1. Standardize Teacher Table (Rename teacher to teachers)
        cursor.execute("SHOW TABLES LIKE 'teacher'")
        if cursor.fetchone():
            print("Renaming 'teacher' table to 'teachers'...")
            try:
                cursor.execute("RENAME TABLE teacher TO teachers")
                conn.commit()
            except mysql.connector.Error as err:
                print(f"Rename failed (maybe 'teachers' already exists?): {err}")

        # 2. Ensure 'teachers' table has all required realistic columns
        print("Verifying 'teachers' table columns...")
        cursor.execute("SHOW COLUMNS FROM teachers")
        existing_cols = [row[0] for row in cursor.fetchall()]
        
        required_updates = [
            ("grade", "VARCHAR(50) DEFAULT 'General'"),
            ("subject", "VARCHAR(100) DEFAULT 'All'"),
            ("date_of_birth", "DATE"),
            ("gender", "ENUM('Male', 'Female', 'Other') DEFAULT 'Male'"),
            ("department", "VARCHAR(100)"),
            ("qualification", "VARCHAR(200)"),
            ("specialization", "VARCHAR(200)"),
            ("profile_picture", "VARCHAR(500)"),
            ("hire_date", "DATE"),
            ("address", "TEXT"),
            ("city", "VARCHAR(100)"),
            ("state", "VARCHAR(100)"),
            ("postal_code", "VARCHAR(20)")
        ]
        
        for col, definition in required_updates:
            if col not in existing_cols:
                print(f"Adding missing column '{col}' to 'teachers'...")
                cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col} {definition}")
        
        conn.commit()

        # 3. Hash plain-text passwords for default accounts
        print("Checking for plain-text default passwords...")
        default_passwords = ['admin1234', 'student123', 'teacher123']
        for pwd in default_passwords:
            hashed = hash_password(pwd)
            # Find users with plain text password (length mismatch or exact match)
            # Actually, just update if they match the plain text exactly.
            cursor.execute("SELECT id, username FROM users WHERE password = %s", (pwd,))
            found = cursor.fetchall()
            for user_id, username in found:
                print(f"Hashing password for user: {username}")
                cursor.execute("UPDATE users SET password = %s WHERE id = %s", (hashed, user_id))
        
        conn.commit()

        # 4. Verify Result Tables
        print("Verifying result tables for all grades...")
        grades = [
            "kg_o", "kg_1", "kg_2", "kg_3",
            "grade_1", "grade_2", "grade_3", "grade_4", "grade_5", 
            "grade_6", "grade_7", "grade_8", "grade_9", "grade_10",
            "grade_11_natural", "grade_11_social", "grade_12_natural", "grade_12_social"
        ]
        
        for grade in grades:
            table_name = f"result_{grade}"
            cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            if not cursor.fetchone():
                print(f"Creating missing result table: {table_name}")
                cursor.execute(f"""
                    CREATE TABLE {table_name} (
                        result_id INT AUTO_INCREMENT PRIMARY KEY,
                        student_id VARCHAR(50) NOT NULL,
                        academic_year VARCHAR(20) NOT NULL,
                        subject_name VARCHAR(100) NOT NULL,
                        mid DECIMAL(5,2) DEFAULT 0,
                        final DECIMAL(5,2) DEFAULT 0,
                        assignment DECIMAL(5,2) DEFAULT 0,
                        quiz DECIMAL(5,2) DEFAULT 0,
                        total DECIMAL(6,2) GENERATED ALWAYS AS (mid + final + assignment + quiz) STORED,
                        result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_student (student_id),
                        UNIQUE KEY unique_student_subject (student_id, academic_year, subject_name)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """)
            else:
                # Ensure student_id and academic_year exist and are indexed/unique
                cursor.execute(f"SHOW COLUMNS FROM {table_name}")
                cols = [c[0] for c in cursor.fetchall()]
                if 'academic_year' not in cols:
                    print(f"Updating {table_name} with academic_year...")
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN academic_year VARCHAR(20) NOT NULL DEFAULT '2025/2026'")
        
        conn.commit()
        print("Migration and standardization complete!")

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return False
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
    return True

if __name__ == "__main__":
    migrate()
