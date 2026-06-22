import mysql.connector
from config import DB_CONFIG

def fix():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Teachers Table - Add all possible columns code might look for
        cursor.execute("SHOW COLUMNS FROM teachers")
        cols = [c[0] for c in cursor.fetchall()]
        additions = [
            ('created_at', 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
            ('role', 'VARCHAR(100)'),
            ('department', 'VARCHAR(100)'),
            ('grade', 'VARCHAR(100)'),
            ('subject', 'VARCHAR(100)'),
            ('hire_date', 'DATE'),
            ('date_of_birth', 'DATE'),
            ('certificate_path', 'VARCHAR(500)'),
            ('profile_picture', 'VARCHAR(500)')
        ]
        for col, dtype in additions:
            if col not in cols:
                print(f"Adding {col} to teachers...")
                cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col} {dtype}")

        # 2. Students Table
        cursor.execute("SHOW TABLES LIKE 'students'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT UNIQUE,
                    student_id VARCHAR(50) UNIQUE,
                    first_name VARCHAR(100),
                    last_name VARCHAR(100),
                    email VARCHAR(150),
                    phone VARCHAR(20),
                    current_year INT DEFAULT 1,
                    current_semester INT DEFAULT 1,
                    status VARCHAR(20) DEFAULT 'Active'
                )
            """)

        # 3. Teacher Courses (The Multi-Subject Assignment Table)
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
        else:
            cursor.execute("SHOW COLUMNS FROM teacher_courses")
            tc_cols = [c[0] for c in cursor.fetchall()]
            if 'semester' not in tc_cols:
                cursor.execute("ALTER TABLE teacher_courses ADD COLUMN semester VARCHAR(20)")
            if 'is_active' not in tc_cols:
                cursor.execute("ALTER TABLE teacher_courses ADD COLUMN is_active BOOLEAN DEFAULT TRUE")

        # 4. Courses Table (Master list)
        cursor.execute("SHOW TABLES LIKE 'courses'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE courses (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    course_name VARCHAR(100),
                    course_code VARCHAR(20) UNIQUE,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """)

        # 5. Applications Table (Source of truth)
        cursor.execute("SHOW TABLES LIKE 'applications'")
        if not cursor.fetchone():
             cursor.execute("""
                CREATE TABLE applications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50),
                    first_name VARCHAR(100),
                    last_name VARCHAR(100),
                    application_status VARCHAR(50) DEFAULT 'Submitted',
                    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        conn.commit()
        print("Schema Harmonization Complete.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    fix()
