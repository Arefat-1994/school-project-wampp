import mysql.connector
from config import DB_CONFIG

def fix_database_final():
    print("Starting Final Database Fix...")
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Fix registration_settings
        print("Checking 'registration_settings'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registration_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                grade_level VARCHAR(50) NOT NULL UNIQUE,
                is_open BOOLEAN DEFAULT TRUE,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                updated_by INT,
                FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
        """)
        
        # Insert defaults if empty
        grades = [
            'O', 'KG1', 'KG2', 'KG3',
            '1', '2', '3', '4', '5', '6', '7', '8', '9', '10',
            '11_natural', '12_natural', '11_social', '12_social'
        ]
        
        for g in grades:
            cursor.execute("INSERT IGNORE INTO registration_settings (grade_level, is_open) VALUES (%s, TRUE)", (g,))
            
        print("registration_settings fixed and populated.")

        # 2. Fix student_registrations
        print("Checking 'student_registrations'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_registrations (
                registration_id INT AUTO_INCREMENT PRIMARY KEY,
                application_id INT NOT NULL,
                grade_level VARCHAR(50) NOT NULL,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status ENUM('Registered', 'Dropped') DEFAULT 'Registered',
                UNIQUE KEY unique_student_registration (application_id, grade_level),
                FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
        """)
        print("student_registrations fixed.")

        # 3. Create generic grade tables if they don't exist (safety net)
        tables = [
            'kg_o', 'kg_1', 'kg_2', 'kg_3',
            'grade_1', 'grade_2', 'grade_3', 'grade_4', 'grade_5', 
            'grade_6', 'grade_7', 'grade_8', 'grade_9', 'grade_10',
            'grade_11_natural', 'grade_12_natural', 'grade_11_social', 'grade_12_social'
        ]
        
        for t in tables:
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {t} (subject_id INT AUTO_INCREMENT PRIMARY KEY, subject_name VARCHAR(100), level VARCHAR(10))")
            
        conn.commit()
        print("All tables verified.")
        
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_database_final()
