import mysql.connector
from config import DB_CONFIG

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def fix_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    print("--- Fixing Dashboard Tables ---")

    # 1. Fix Announcements Table
    print("\n1. Recreating 'announcements' table...")
    try:
        cursor.execute("DROP TABLE IF EXISTS announcements")
        create_announcements = """
        CREATE TABLE announcements (
            id INT AUTO_INCREMENT PRIMARY KEY,
            created_by INT,
            title VARCHAR(255) NOT NULL,
            content TEXT,
            target_role VARCHAR(50) DEFAULT 'All',
            priority VARCHAR(20) DEFAULT 'Normal',
            is_active BOOLEAN DEFAULT TRUE,
            start_date DATE,
            end_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
        )
        """
        cursor.execute(create_announcements)
        print("   -> 'announcements' table created successfully.")
    except Exception as e:
        print(f"   -> Error creating 'announcements': {e}")

    # 2. Fix Result Tables (Add inserted_by column if missing)
    print("\n2. Checking 'result_*' tables for 'inserted_by' column...")
    try:
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        tables = cursor.fetchall()
        
        for (table_name,) in tables:
            print(f"   -> Checking {table_name}...")
            cursor.execute(f"SHOW COLUMNS FROM {table_name} LIKE 'inserted_by'")
            if not cursor.fetchone():
                print(f"      -> Adding 'inserted_by' column to {table_name}...")
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN inserted_by INT")
                # Add foreign key if possible, but might fail if data exists that doesn't match
                # cursor.execute(f"ALTER TABLE {table_name} ADD FOREIGN KEY (inserted_by) REFERENCES users(id)")
            else:
                print(f"      -> 'inserted_by' already exists.")
            
            # Also ensure result_date exists
            cursor.execute(f"SHOW COLUMNS FROM {table_name} LIKE 'result_date'")
            if not cursor.fetchone():
                print(f"      -> Adding 'result_date' column to {table_name}...")
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
                
    except Exception as e:
        print(f"   -> Error processing result tables: {e}")

    conn.commit()
    cursor.close()
    conn.close()
    print("\n--- Database Fixes Completed ---")

if __name__ == "__main__":
    fix_database()
