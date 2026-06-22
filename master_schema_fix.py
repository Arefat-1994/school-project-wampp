import mysql.connector
from config import DB_CONFIG

def align_database():
    print("🚀 Starting Professional Database Alignment...")
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Align registration_settings
        print("🛠 Aligning 'registration_settings'...")
        cursor.execute("DROP TABLE IF EXISTS registration_settings")
        cursor.execute("""
            CREATE TABLE registration_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                academic_year VARCHAR(20) NOT NULL,
                semester VARCHAR(10) NOT NULL,
                registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'CLOSED',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY unique_setting (academic_year, semester)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        # Initialize defaults
        cursor.execute("""
            INSERT IGNORE INTO registration_settings (academic_year, semester, registration_status) 
            VALUES ('2025/2026', '1', 'OPEN'), ('2025/2026', '2', 'CLOSED')
        """)

        # 2. Unify Teacher Data
        print("🛠 Aligning 'teacher_assignments'...")
        cursor.execute("DROP TABLE IF EXISTS teacher_courses")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teacher_assignments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                teacher_id INT NOT NULL,
                grade_level VARCHAR(50) NOT NULL,
                subject_name VARCHAR(100) NOT NULL,
                academic_year VARCHAR(20),
                semester VARCHAR(10) DEFAULT '1',
                assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE,
                UNIQUE KEY unique_assignment (teacher_id, grade_level, subject_name, academic_year, semester)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        # 3. Ensure results tables are standard
        print("🛠 Standardizing 'result_grade_X' tables...")
        grades = [
             "kg_o", "kg_1", "kg_2", "kg_3",
             "grade_1", "grade_2", "grade_3", "grade_4", "grade_5", 
             "grade_6", "grade_7", "grade_8", "grade_9", "grade_10",
             "grade_11_natural", "grade_11_social", "grade_12_natural", "grade_12_social"
        ]
        
        for g in grades:
            table_name = f"result_{g}"
            # Create if not exists with standard schema
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    result_id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50) NOT NULL,
                    subject_name VARCHAR(100) NOT NULL,
                    academic_year VARCHAR(20) DEFAULT '2025/2026',
                    semester ENUM('I', 'II') NOT NULL DEFAULT 'I',
                    mid FLOAT DEFAULT 0,
                    final FLOAT DEFAULT 0,
                    assignment FLOAT DEFAULT 0,
                    quiz FLOAT DEFAULT 0,
                    total FLOAT AS (mid + final + assignment + quiz) STORED,
                    result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_result (student_id, subject_name, academic_year, semester)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # Ensure student_id and semester columns exist and are correct (for existing tables)
            # Add student_id if missing or modify to VARCHAR
            cursor.execute(f"ALTER TABLE {table_name} MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
            
            # Add semester if missing
            cursor.execute(f"SHOW COLUMNS FROM {table_name} LIKE 'semester'")
            if not cursor.fetchone():
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN semester ENUM('I', 'II') NOT NULL DEFAULT 'I' AFTER academic_year")

        # 4. Ensure grade subject reference tables exist (e.g. grade_4)
        print("🛠 Ensuring grade subject reference tables exist...")
        for g in grades:
             cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS `{g}` (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    subject_name VARCHAR(100) NOT NULL UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
             """)

        # 5. Fix column types in main tables
        print("🛠 Fixing column types in main tables...")
        cursor.execute("ALTER TABLE students MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
        cursor.execute("ALTER TABLE applications MODIFY COLUMN student_id VARCHAR(50)")
        cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN student_id VARCHAR(50)")

        conn.commit()
        print("✅ Database successfully aligned and syntax errors prevented!")

    except mysql.connector.Error as err:
        print(f"❌ Error during alignment: {err}")
        if conn:
            conn.rollback()
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    align_database()
