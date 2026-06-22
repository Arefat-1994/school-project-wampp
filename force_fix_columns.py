import mysql.connector
from config import DB_CONFIG

def diagnose_and_fix():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    try:
        # Get all result tables
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        tables = [t[0] for t in cursor.fetchall()]
        
        print(f"Found {len(tables)} result tables: {tables}")
        
        for table in tables:
            print(f"\nChecking {table}...")
            cursor.execute(f"DESCRIBE {table}")
            columns = [c[0] for c in cursor.fetchall()]
            
            if 'inserted_by' not in columns:
                print(f"❌ '{table}' is MISSING 'inserted_by' column. Fixing now...")
                try:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN inserted_by INT")
                    print(f"   ✅ Added 'inserted_by' to {table}")
                except Exception as e:
                    print(f"   ❌ Failed to alter {table}: {e}")
            else:
                print(f"✅ '{table}' has 'inserted_by'.")
                
            if 'result_date' not in columns:
                 print(f"❌ '{table}' is MISSING 'result_date' column. Fixing now...")
                 try:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
                    print(f"   ✅ Added 'result_date' to {table}")
                 except Exception as e:
                    print(f"   ❌ Failed to alter {table}: {e}")
            else:
                 print(f"✅ '{table}' has 'result_date'.")

        conn.commit()

    except Exception as e:
        print(f"Critical Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    diagnose_and_fix()
