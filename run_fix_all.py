import mysql.connector
from config import DB_CONFIG

def fix_all():
    print("Running comprehensive table fix...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open('fix_all_tables.sql', 'r') as f:
            script = f.read()
            
        # Execute line by line or split by ;
        statements = script.split(';')
        for stmt in statements:
            if stmt.strip():
                try:
                    cursor.execute(stmt)
                    print("Executed statement.")
                except mysql.connector.Error as err:
                    print(f"Error: {err}")
        
        conn.commit()
        print("All matching tables verified/created.")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_all()
