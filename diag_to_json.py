import mysql.connector
from config import DB_CONFIG
import json

def diagnostic():
    out = {}
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        # Tables
        cursor.execute("SHOW TABLES")
        out['tables'] = [list(t.values())[0] for t in cursor.fetchall()]
        
        # Schema for key tables
        for table in ['result_grade_1', 'student_registrations', 'students', 'applications', 'families']:
            if table in out['tables']:
                cursor.execute(f"DESCRIBE {table}")
                out[f'schema_{table}'] = cursor.fetchall()
                
                # Sample data
                cursor.execute(f"SELECT * FROM {table} LIMIT 5")
                out[f'sample_{table}'] = cursor.fetchall()
        
        with open("diag_out.json", "w") as f:
            json.dump(out, f, indent=4, default=str)
        print("Diagnostic written to diag_out.json")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    diagnostic()
