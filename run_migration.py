import mysql.connector
from config import DB_CONFIG

def run_migration():
    print("Connecting to database...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open('grade_subjects_migration.sql', 'r') as f:
            sql_script = f.read()
        
        # Split by semicolon and execute each statement
        statements = sql_script.split(';')
        
        print(f"Found {len(statements)} statements to execute.")
        
        for statement in statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                    print("Executed statement.")
                except mysql.connector.Error as err:
                    print(f"Error executing statement: {err}")
                    print(f"Statement: {statement[:100]}...")
        
        conn.commit()
        print("Migration completed successfully!")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
            print("Connection closed.")

if __name__ == "__main__":
    run_migration()
