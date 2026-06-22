import mysql.connector
from config import DB_CONFIG

def run_user_schema():
    print("Applying User Defined Schema...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open('update_schema_user.sql', 'r') as f:
            statements = f.read().split(';')
            
        for stmt in statements:
            if stmt.strip():
                try:
                    cursor.execute(stmt)
                    print("Executed SQL statement.")
                except mysql.connector.Error as err:
                    print(f"Error: {err}")
                    
        conn.commit()
        print("Schema applied successfully.")
        
    except mysql.connector.Error as err:
        print(f"Connection Error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    run_user_schema()
