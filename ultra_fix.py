import mysql.connector
import sys
import datetime

# Hardcode config to bypass potential import issues if any
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'school_db_2' 
}

# Try importing from config if possible, else use hardcoded fallback
try:
    from config import DB_CONFIG as CFG
    DB_CONFIG = CFG
except:
    pass

LOG_FILE = "fix_log.txt"

def log(msg):
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.datetime.now()}: {msg}\n")
    print(msg)

def ultra_fix():
    log("Starting Ultra Fix...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        log("Connected to database.")
        
        # 1. Get all tables
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        log(f"Found {len(tables)} total tables.")

        # 2. Filter result tables
        res_tables = [t for t in tables if t.startswith('result_')]
        log(f"Found {len(res_tables)} result tables: {res_tables}")

        # 3. Fix each result table
        for table in res_tables:
            log(f"Processing {table}...")
            
            # Check columns
            cursor.execute(f"DESCRIBE {table}")
            columns = [c[0] for c in cursor.fetchall()]
            
            # Fix inserted_by
            if 'inserted_by' not in columns:
                log(f"   -> Missing 'inserted_by'. Adding...")
                try:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN inserted_by INT")
                    log("      -> Success.")
                except Exception as e:
                    log(f"      -> FAILED: {e}")
            else:
                log("   -> Has 'inserted_by'.")
                
            # Fix result_date
            if 'result_date' not in columns:
                log(f"   -> Missing 'result_date'. Adding...")
                try:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
                    log("      -> Success.")
                except Exception as e:
                    log(f"      -> FAILED: {e}")
            else:
                log("   -> Has 'result_date'.")

        # 4. Verify Announcements
        log("Checking announcements table...")
        if 'announcements' in tables:
            cursor.execute("DESCRIBE announcements")
            acols = [c[0] for c in cursor.fetchall()]
            log(f"Announcements columns: {acols}")
            # Identify missing
            req = ['target_role', 'priority', 'start_date', 'end_date']
            missing = [c for c in req if c not in acols]
            if missing:
                log(f"Missing columns in announcements: {missing}. Recreating...")
                cursor.execute("DROP TABLE announcements")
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
                cursor.execute(create_announcements)
                log("Announcements table recreated.")
            else:
                log("Announcements table looks correct.")
        
        conn.commit()
        log("All fixes committed.")
        conn.close()

    except Exception as e:
        log(f"CRITICAL ERROR: {e}")

if __name__ == "__main__":
    ultra_fix()
