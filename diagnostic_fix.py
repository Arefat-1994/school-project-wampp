import mysql.connector
from config import DB_CONFIG

def diagnostic_fix():
    print(f"--- DATABASE DIAGNOSTIC & FIX ---")
    print(f"Target: Host={DB_CONFIG['host']}, Port={DB_CONFIG['port']}, DB={DB_CONFIG['database']}")
    
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. VERIFY DATABASE
        cursor.execute("SELECT DATABASE()")
        db_name = cursor.fetchone()[0]
        print(f"Connected to database: '{db_name}'")
        
        if db_name != 'school':
            print("WARNING: Connected to wrong database? Expected 'school'.")

        # 2. CHECK TABLES
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        print(f"Current Tables ({len(tables)}): {', '.join(tables)}")
        
        # 3. FIX REGISTRATION_SETTINGS
        print("\nChecking 'registration_settings'...")
        if 'registration_settings' not in tables:
            print("Table MISSING. Creating now...")
            cursor.execute("""
                CREATE TABLE registration_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    grade_level VARCHAR(50) NOT NULL UNIQUE,
                    is_open BOOLEAN DEFAULT TRUE,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    updated_by INT
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
            """)
            print("Table created.")
            
            # Populate
            grades = [
                'O', 'KG1', 'KG2', 'KG3',
                '1', '2', '3', '4', '5', '6', '7', '8', '9', '10',
                '11_natural', '12_natural', '11_social', '12_social'
            ]
            vals = [(g, 1) for g in grades]
            cursor.executemany("INSERT IGNORE INTO registration_settings (grade_level, is_open) VALUES (%s, %s)", vals)
            print(f"Inserted {cursor.rowcount} default rows.")
        else:
            print("Table EXISTS. Verifying content...")
            cursor.execute("SELECT count(*) FROM registration_settings")
            count = cursor.fetchone()[0]
            print(f"Row count: {count}")
            if count == 0:
                print("Table empty. Populating...")
                grades = [
                    'O', 'KG1', 'KG2', 'KG3',
                    '1', '2', '3', '4', '5', '6', '7', '8', '9', '10',
                    '11_natural', '12_natural', '11_social', '12_social'
                ]
                vals = [(g, 1) for g in grades]
                cursor.executemany("INSERT IGNORE INTO registration_settings (grade_level, is_open) VALUES (%s, %s)", vals)
                print("Populated.")
        
        conn.commit()
        print("\n--- DONE ---")
        
    except mysql.connector.Error as err:
        print(f"CRITICAL ERROR: {err}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    diagnostic_fix()
