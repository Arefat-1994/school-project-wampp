import mysql.connector
from config import DB_CONFIG

def fix_announcements():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("Ensuring 'announcements' table is correct...")
        
        # Check if table exists
        cursor.execute("SHOW TABLES LIKE 'announcements'")
        if not cursor.fetchone():
            print("Table doesn't exist, creating it...")
            cursor.execute("""
                CREATE TABLE announcements (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    created_by INT,
                    title VARCHAR(255) NOT NULL,
                    content TEXT,
                    target_role VARCHAR(100) DEFAULT 'All',
                    priority VARCHAR(20) DEFAULT 'Normal',
                    is_active BOOLEAN DEFAULT TRUE,
                    start_date DATE,
                    end_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
                )
            """)
        else:
            print("Table exists, widening 'target_role' and 'priority' columns...")
            cursor.execute("ALTER TABLE announcements MODIFY COLUMN target_role VARCHAR(100) DEFAULT 'All'")
            cursor.execute("ALTER TABLE announcements MODIFY COLUMN priority VARCHAR(50) DEFAULT 'Normal'")
        
        conn.commit()
        print("Success.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_announcements()
