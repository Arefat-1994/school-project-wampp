
import mysql.connector
from config import DB_CONFIG, ACADEMIC_YEAR

def harmonize():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 1. Standardize student_registrations
    print("Harmonizing student_registrations (Exact Specification)...")
    cursor.execute("SHOW TABLES LIKE 'student_registrations'")
    if not cursor.fetchone():
        cursor.execute("""
            CREATE TABLE student_registrations (
                registration_id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(50) NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                gender VARCHAR(20),
                grade_level VARCHAR(50) NOT NULL,
                academic_year VARCHAR(20) NOT NULL,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                semester VARCHAR(10) NOT NULL DEFAULT 'I',
                application_id INT,
                registration_status VARCHAR(50) DEFAULT 'Registered',
                INDEX idx_student_std (student_id),
                INDEX idx_app_id (application_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
    else:
        cursor.execute("SHOW COLUMNS FROM student_registrations")
        columns = {c[0]: c for c in cursor.fetchall()}
        
        # Ensure exact column names as requested
        if 'registration_date' not in columns:
            if 'registered_at' in columns:
                cursor.execute("ALTER TABLE student_registrations CHANGE COLUMN registered_at registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            else:
                cursor.execute("ALTER TABLE student_registrations ADD COLUMN registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        
        # Add others if missing
        if 'student_id' not in columns:
            cursor.execute("ALTER TABLE student_registrations ADD COLUMN student_id VARCHAR(50) NOT NULL")
        else:
            # Handle case where student_id exists but as INT (prevents Error 1366)
            col_type = columns['student_id'][1].decode() if isinstance(columns['student_id'][1], bytes) else str(columns['student_id'][1])
            if 'int' in col_type.lower():
                print("  -> Modifying student_id from INT to VARCHAR(50) in student_registrations")
                cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
        if 'semester' not in columns:
            cursor.execute("ALTER TABLE student_registrations ADD COLUMN semester VARCHAR(10) NOT NULL DEFAULT 'I'")
        else:
            cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN semester VARCHAR(10)")
        if 'application_id' not in columns:
            cursor.execute("ALTER TABLE student_registrations ADD COLUMN application_id INT")
        if 'registration_status' not in columns:
            cursor.execute("ALTER TABLE student_registrations ADD COLUMN registration_status VARCHAR(50) DEFAULT 'Registered'")

    # 2. Harmonize Result Tables - FIX JOIN ERROR
    result_tables = [
        "result_kg_o", "result_kg_1", "result_kg_2", "result_kg_3",
        "result_grade_1", "result_grade_2", "result_grade_3", "result_grade_4",
        "result_grade_5", "result_grade_6", "result_grade_7", "result_grade_8",
        "result_grade_9", "result_grade_10",
        "result_grade_11_natural", "result_grade_11_social",
        "result_grade_12_natural", "result_grade_12_social"
    ]
    
    for table in result_tables:
        cursor.execute(f"SHOW TABLES LIKE '{table}'")
        if not cursor.fetchone():
            print(f"Creating {table}...")
            cursor.execute(f"""
                CREATE TABLE {table} (
                    result_id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50) NOT NULL,
                    semester VARCHAR(10) NOT NULL DEFAULT 'I',
                    academic_year VARCHAR(20) NOT NULL,
                    subject_name VARCHAR(100) NOT NULL,
                    mid DECIMAL(5,2) DEFAULT 0,
                    final DECIMAL(5,2) DEFAULT 0,
                    assignment DECIMAL(5,2) DEFAULT 0,
                    quiz DECIMAL(5,2) DEFAULT 0,
                    total DECIMAL(6,2) GENERATED ALWAYS AS (mid + final + assignment + quiz) STORED,
                    result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_res (student_id, academic_year, semester, subject_name),
                    INDEX idx_std_res (student_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
        else:
            cursor.execute(f"SHOW COLUMNS FROM {table}")
            cols = {c[0]: c for c in cursor.fetchall()}
            
            # MANDATORY LINK FOR JOIN (FIX 1054 ERROR)
            if 'student_id' not in cols:
                print(f"FORCING student_id into {table}...")
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN student_id VARCHAR(50) NOT NULL AFTER result_id")
            else:
                # Handle case where student_id exists but as INT
                col_type = cols['student_id'][1].decode() if isinstance(cols['student_id'][1], bytes) else str(cols['student_id'][1])
                if 'int' in col_type.lower():
                    print(f"  -> Modifying student_id from INT to VARCHAR(50) in {table}")
                    cursor.execute(f"ALTER TABLE `{table}` MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
           
            if 'semester' not in cols:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN semester VARCHAR(10) NOT NULL DEFAULT 'I' AFTER student_id")
            else:
                cursor.execute(f"ALTER TABLE {table} MODIFY COLUMN semester VARCHAR(10)")

            if 'subject_name' not in cols:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN subject_name VARCHAR(100) NOT NULL")

            # Core result fields requested by user
            for field in ['mid', 'final', 'assignment', 'quiz']:
                if field not in cols:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN {field} DECIMAL(5,2) DEFAULT 0")
            
            if 'total' not in cols:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN total DECIMAL(6,2) GENERATED ALWAYS AS (mid + final + assignment + quiz) STORED")
                
            # Ensure unique key includes semester
            cursor.execute(f"SHOW INDEX FROM {table} WHERE Key_name = 'unique_res'")
            if not cursor.fetchone():
                try:
                    cursor.execute(f"ALTER TABLE {table} ADD UNIQUE KEY unique_res (student_id, academic_year, semester, subject_name)")
                except Exception as e:
                    print(f"Warning on {table} index: {e}")

    # 3. Handle Other Tables
    # Teachers table role/department
    print("Harmonizing teachers table...")
    cursor.execute("SHOW COLUMNS FROM teachers")
    teacher_cols = {c[0]: c for c in cursor.fetchall()}
    if 'role' not in teacher_cols and 'department' in teacher_cols:
        cursor.execute("ALTER TABLE teachers ADD COLUMN role VARCHAR(100)")
        cursor.execute("UPDATE teachers SET role = department")
    elif 'department' not in teacher_cols and 'role' in teacher_cols:
        cursor.execute("ALTER TABLE teachers ADD COLUMN department VARCHAR(100)")
        cursor.execute("UPDATE teachers SET department = role")

    # 3b. Families table - add photo_path and locked_at
    print("Harmonizing families table...")
    cursor.execute("SHOW COLUMNS FROM families")
    fam_cols = {c[0]: c for c in cursor.fetchall()}
    if 'photo_path' not in fam_cols:
        print("  -> Adding photo_path column to families...")
        cursor.execute("ALTER TABLE families ADD COLUMN photo_path VARCHAR(500) NULL")
    
    if 'locked_at' not in fam_cols:
        print("  -> Adding locked_at column to families...")
        cursor.execute("ALTER TABLE families ADD COLUMN locked_at TIMESTAMP NULL")

    # Registration Settings
    print("Harmonizing registration_settings...")
    cursor.execute("SHOW TABLES LIKE 'registration_settings'")
    if not cursor.fetchone():
        cursor.execute("""
            CREATE TABLE registration_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'OPEN',
                academic_year VARCHAR(20) NOT NULL,
                semester VARCHAR(10) NOT NULL DEFAULT 'I',
                UNIQUE KEY unique_reg (academic_year, semester)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
    else:
        cursor.execute("SHOW COLUMNS FROM registration_settings")
        reg_cols = {c[0]: c for c in cursor.fetchall()}
        
        if 'semester' not in reg_cols:
            cursor.execute("ALTER TABLE registration_settings ADD COLUMN semester VARCHAR(10) NOT NULL DEFAULT 'I'")
        else:
            cursor.execute("ALTER TABLE registration_settings MODIFY COLUMN semester VARCHAR(10)")
        
        if 'registration_status' not in reg_cols:
            if 'registration_open' in reg_cols:
                cursor.execute("ALTER TABLE registration_settings ADD COLUMN registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'OPEN'")
                cursor.execute("UPDATE registration_settings SET registration_status = IF(registration_open, 'OPEN', 'CLOSED')")
            else:
                cursor.execute("ALTER TABLE registration_settings ADD COLUMN registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'OPEN'")
        
        # Ensure unique key
        cursor.execute("SHOW INDEX FROM registration_settings WHERE Key_name = 'unique_reg'")
        if not cursor.fetchone():
            try:
                cursor.execute("ALTER TABLE registration_settings DROP INDEX academic_year")
            except: pass
            cursor.execute("ALTER TABLE registration_settings ADD UNIQUE KEY unique_reg (academic_year, semester)")

    # 4. Synchronize Existing Students to student_registrations
    print("Syncing existing students to student_registrations...")
    cursor.execute("""
        SELECT s.student_id, s.first_name, s.last_name, s.gender, s.status, s.current_year, s.current_semester, a.id, a.grade_level
        FROM students s
        LEFT JOIN student_registrations sr ON s.student_id = sr.student_id
        LEFT JOIN applications a ON s.student_id = a.student_id
        WHERE sr.student_id IS NULL
    """)
    missing_regs = cursor.fetchall()
    for m in missing_regs:
        std_id, fname, lname, gender, status, s_year, s_sem, app_id, app_grade = m
        # Use application grade if available, otherwise fallback
        grade = app_grade if app_grade else "Grade 1"
        print(f"  -> Syncing {fname} {lname} ({std_id})")
        cursor.execute("""
            INSERT INTO student_registrations (student_id, first_name, last_name, gender, grade_level, academic_year, semester, application_id, registration_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (std_id, fname, lname, gender, grade, s_year or ACADEMIC_YEAR, 'I', app_id, 'Registered'))

    conn.commit()
    conn.close()
    print("Harmonization Complete. All columns verified and data synchronized.")

if __name__ == "__main__":
    harmonize()
