import mysql.connector
from config import DB_CONFIG

# Unified Grade Levels across the system
UNIFIED_GRADES = [
    "KG O", "KG 1", "KG 2", "KG 3",
    "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", 
    "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10",
    "Grade 11 Natural", "Grade 11 Social", "Grade 12 Natural", "Grade 12 Social"
]

def standardize():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Teachers Table - Force all columns
        cursor.execute("SHOW COLUMNS FROM teachers")
        existing_cols = {c[0]: c[1] for c in cursor.fetchall()}
        
        expected_additions = [
            ('user_id', 'INT UNIQUE'),
            ('date_of_birth', 'DATE'),
            ('gender', 'VARCHAR(20)'),
            ('phone', 'VARCHAR(20)'),
            ('role', 'VARCHAR(100)'),
            ('hire_date', 'DATE'),
            ('certificate_path', 'VARCHAR(500)'),
            ('profile_picture', 'VARCHAR(500)'),
            ('status', "VARCHAR(20) DEFAULT 'Active'"),
            ('created_at', 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
            ('department', 'VARCHAR(100)'), # Legacy support to stop "Unknown column" errors in old scripts
            ('grade', 'VARCHAR(100)'),      # Legacy support
            ('subject', 'VARCHAR(100)')     # Legacy support
        ]

        for col, dtype in expected_additions:
            if col not in existing_cols:
                print(f"Adding column {col}...")
                cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col} {dtype}")
        
        # 2. Teacher Courses Table
        cursor.execute("SHOW TABLES LIKE 'teacher_courses'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE teacher_courses (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    teacher_id INT,
                    grade_level VARCHAR(50),
                    subject_name VARCHAR(100),
                    academic_year VARCHAR(20),
                    semester VARCHAR(20),
                    is_active BOOLEAN DEFAULT TRUE,
                    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        conn.commit()
        print("Database Schema Standardized Successfully.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Standardization Error: {e}")

if __name__ == '__main__':
    standardize()
