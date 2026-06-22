import mysql.connector
from config import DB_CONFIG

def final_fix():
    print("Starting Final System Alignment...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Check existing tables
        cursor.execute("SHOW TABLES")
        tables = [t[0].lower() for t in cursor.fetchall()]
        print(f"Existing tables: {tables}")
        
        # 2. Ensure teacher_assignments exists
        # If teacher_courses exists and teacher_assignments doesn't, rename it
        if 'teacher_courses' in tables and 'teacher_assignments' not in tables:
            print("Renaming teacher_courses to teacher_assignments...")
            cursor.execute("RENAME TABLE teacher_courses TO teacher_assignments")
        elif 'teacher_assignments' not in tables:
            print("Creating teacher_assignments table...")
            cursor.execute("""
                CREATE TABLE teacher_assignments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    teacher_id INT NOT NULL,
                    grade_level VARCHAR(50) NOT NULL,
                    subject_name VARCHAR(100) NOT NULL,
                    academic_year VARCHAR(20),
                    semester VARCHAR(10) DEFAULT '1',
                    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE
                )
            """)
        
        # 3. Add semester column if missing in teacher_assignments
        cursor.execute("DESCRIBE teacher_assignments")
        cols = [c[0].lower() for c in cursor.fetchall()]
        if 'semester' not in cols:
            print("Adding semester column to teacher_assignments...")
            cursor.execute("ALTER TABLE teacher_assignments ADD COLUMN semester VARCHAR(10) DEFAULT '1'")
            
        # 4. Ensure registration_settings is correct
        if 'registration_settings' not in tables:
            print("Creating registration_settings...")
            cursor.execute("""
                CREATE TABLE registration_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    academic_year VARCHAR(20) NOT NULL,
                    semester VARCHAR(10) NOT NULL,
                    registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'CLOSED',
                    UNIQUE KEY unique_setting (academic_year, semester)
                )
            """)
        else:
            # Check for grade_level column which we want to remove/make nullable if it exists
            cursor.execute("DESCRIBE registration_settings")
            reg_cols = [c[0].lower() for c in cursor.fetchall()]
            if 'grade_level' in reg_cols:
                print("Modifying registration_settings to make grade_level nullable...")
                cursor.execute("ALTER TABLE registration_settings MODIFY COLUMN grade_level VARCHAR(50) NULL")

        conn.commit()
        print("Final Alignment Successful!")
        
    except Exception as e:
        print(f"Alignment Failed: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    final_fix()
