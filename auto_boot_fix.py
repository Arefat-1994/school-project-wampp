import mysql.connector
from config import DB_CONFIG

def fix_all():
    print("Running Auto Boot Fix...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        tables = [t[0] for t in cursor.fetchall()]
        
        for t in tables:
            print(f"Checking {t}...")
            try:
                cursor.execute(f"ALTER TABLE {t} ADD COLUMN inserted_by INT")
                print(f"Fixed {t} (Added inserted_by)")
            except:
                pass
                
            try:
                cursor.execute(f"ALTER TABLE {t} ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
                print(f"Fixed {t} (Added result_date)")
            except:
                pass
        
        conn.commit()
        conn.close()
        print("Done.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_all()
