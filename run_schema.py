import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

SQL_FILE = 'database_schema.sql'

# Use DB_CONFIG but connect without specifying database to allow CREATE DATABASE
cfg = DB_CONFIG.copy()
if 'database' in cfg:
    cfg.pop('database')

try:
    conn = mysql.connector.connect(**cfg)
    cursor = conn.cursor()
    with open(SQL_FILE, 'r', encoding='utf-8') as f:
        sql = f.read()

    # Split statements by semicolon while preserving statements that end with ;\n
    statements = [s.strip() for s in sql.split(';') if s.strip()]

    for stmt in statements:
        try:
            cursor.execute(stmt)
        except mysql.connector.Error as e:
            print(f"Error executing statement:\n{stmt[:200]}...\nError: {e}")
    conn.commit()
    print("Schema executed successfully.")
except Error as e:
    print(f"Could not connect or execute schema: {e}")
finally:
    try:
        cursor.close()
        conn.close()
    except:
        pass
