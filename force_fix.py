import mysql.connector
from config import DB_CONFIG

def force_fix():
    print("Starting database fix...")
    conn = None
    cursor = None
    try:
        # Connect to database
        print(f"Connecting to {DB_CONFIG['host']}...")
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("Connected successfully.")

        # Check existing tables
        cursor.execute("SHOW TABLES LIKE 'student_registrations'")
        result = cursor.fetchone()
        if result:
            print("Table 'student_registrations' ALREADY EXISTS.")
        else:
            print("Table 'student_registrations' MISSING. Creating now...")
            
        # Create Table SQL
        create_sql = """
        CREATE TABLE IF NOT EXISTS student_registrations (
            registration_id INT AUTO_INCREMENT PRIMARY KEY,
            application_id INT NOT NULL,
            grade_level VARCHAR(50) NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status ENUM('Registered', 'Dropped') DEFAULT 'Registered',
            UNIQUE KEY unique_student_registration (application_id, grade_level),
            FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
        """
        
        cursor.execute(create_sql)
        print("Create statement executed.")
        
        # Verify again
        cursor.execute("SHOW TABLES LIKE 'student_registrations'")
        if cursor.fetchone():
            print("VERIFICATION: Table 'student_registrations' exists now.")
        else:
            print("CRITICAL ERROR: Table still does not exist after creation attempt.")

        conn.commit()
        print("Changes committed.")

    except mysql.connector.Error as err:
        print(f"MySQL Error: {err}")
    except Exception as e:
        print(f"General Error: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
        print("Connection closed.")

if __name__ == "__main__":
    force_fix()
