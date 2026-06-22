import mysql.connector
from config import DB_CONFIG

def nuclear_fix():
    print("Running NUCLEAR database fix...")
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Drop registration_settings if it exists to clear any weird state
        print("Dropping 'registration_settings' if exists...")
        cursor.execute("DROP TABLE IF EXISTS registration_settings")
        
        # 2. Recreate it clean
        print("Creating 'registration_settings'...")
        cursor.execute("""
            CREATE TABLE registration_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                grade_level VARCHAR(50) NOT NULL UNIQUE,
                is_open BOOLEAN DEFAULT TRUE,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                updated_by INT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
        """)
        
        # 3. Populate it
        print("Populating settings...")
        grades = [
            'O', 'KG1', 'KG2', 'KG3',
            '1', '2', '3', '4', '5', '6', '7', '8', '9', '10',
            '11_natural', '12_natural', '11_social', '12_social'
        ]
        val_list = [(g, 1) for g in grades] # 1 = True
        cursor.executemany("INSERT INTO registration_settings (grade_level, is_open) VALUES (%s, %s)", val_list)
        
        # 4. Ensure student_registrations exists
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
        
        conn.commit()
        print("NUCLEAR FIX COMPLETED SUCCESSFULLY.")
        
    except mysql.connector.Error as err:
        print(f"MySQL Error: {err}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    nuclear_fix()
