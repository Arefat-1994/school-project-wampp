import mysql.connector
import json
from config import DB_CONFIG

def inspect():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    tables = ['students', 'applications', 'student_registrations', 'users', 'registration_settings']
    schema = {}
    
    for table in tables:
        try:
            cursor.execute(f"DESCRIBE {table}")
            schema[table] = [row for row in cursor.fetchall()]
        except:
            schema[table] = "MISSING"
            
    print(json.dumps(schema, indent=2, default=str))
    conn.close()

if __name__ == "__main__":
    inspect()
