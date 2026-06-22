
import mysql.connector
from config import DB_CONFIG

def setup_families_table():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        table_sql = """
        CREATE TABLE IF NOT EXISTS families (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNIQUE,
            family_id VARCHAR(50) UNIQUE,
            father_name VARCHAR(100),
            father_occupation VARCHAR(100),
            father_phone VARCHAR(20),
            father_email VARCHAR(150),
            mother_name VARCHAR(100),
            mother_occupation VARCHAR(100),
            mother_phone VARCHAR(20),
            mother_email VARCHAR(150),
            guardian_name VARCHAR(100),
            guardian_relation VARCHAR(50),
            guardian_phone VARCHAR(20),
            guardian_email VARCHAR(150),
            address VARCHAR(255),
            city VARCHAR(100),
            state VARCHAR(100),
            postal_code VARCHAR(20),
            emergency_contact VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_family_id (family_id),
            INDEX idx_father_phone (father_phone),
            INDEX idx_mother_phone (mother_phone),
            INDEX idx_guardian_phone (guardian_phone)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
        """
        cursor.execute(table_sql)
        conn.commit()
        print("Families table ensured.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    setup_families_table()
