import mysql.connector
from config import DB_CONFIG

def fix_tables():
    print("Fixing tables...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open('fix_tables.sql', 'r') as f:
            statements = f.read().split(';')
            
        for stmt in statements:
            if stmt.strip():
                try:
                    cursor.execute(stmt)
                    print("Executed statement.")
                except mysql.connector.Error as err:
                    print(f"Error: {err}")
        
        conn.commit()
        print("Tables fixed.")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_tables()
