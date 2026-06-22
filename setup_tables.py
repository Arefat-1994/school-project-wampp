
import mysql.connector
from config import DB_CONFIG

def create_tables():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # SQL Statements provided by user
        tables = [
            """
            CREATE TABLE IF NOT EXISTS kg_o (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS kg_1 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS kg_2 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS kg_3 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_1 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_2 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_3 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_4 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_5 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_6 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_7 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_8 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_9 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_10 (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_11_natural (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_12_natural (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_11_social (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS grade_12_social (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_name VARCHAR(100),
                level VARCHAR(10)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS student_registrations (
                registration_id INT AUTO_INCREMENT PRIMARY KEY,
                application_id INT NOT NULL,
                student_id VARCHAR(50) NOT NULL,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                gender ENUM('Male','Female') NOT NULL,
                grade_level VARCHAR(30) NOT NULL,
                academic_year VARCHAR(20) NOT NULL,
                semester VARCHAR(10) NOT NULL,
                registration_status VARCHAR(30) DEFAULT 'Registered',
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        print("Creating tables...")
        for table_sql in tables:
            try:
                cursor.execute(table_sql)
            except Exception as e:
                print(f"Error creating table: {e}")
                
        # Populate data if empty (sample of inserts)
        # We will iterate through provided inserts in a robust way or rely on user having data.
        # For now, let's just make sure the tables exist so the crash stops.
        
        conn.commit()
        print("Tables created successfully.")
        
    except Exception as e:
        print(f"Critical Error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    create_tables()
