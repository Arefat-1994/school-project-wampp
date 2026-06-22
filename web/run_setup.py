import mysql.connector
import os

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

def run_sql_file(filename):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open(filename, 'r') as f:
            sql_commands = f.read().split(';')
            
        for command in sql_commands:
            if command.strip():
                try:
                    cursor.execute(command)
                except Exception as e:
                    print(f"Error executing command: {e}")
                    
        conn.commit()
        cursor.close()
        conn.close()
        print(f"Successfully executed {filename}")
    except Exception as e:
        print(f"Failed to connect or execute: {e}")

if __name__ == "__main__":
    sql_path = r"c:\Users\User\Desktop\Train\learnp\wampp\web\setup_web_db.sql"
    if os.path.exists(sql_path):
        run_sql_file(sql_path)
    else:
        print("SQL file not found")
