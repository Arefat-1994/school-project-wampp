
import mysql.connector
from config import DB_CONFIG

def fix_student_id_type():
    output = []
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        tables_to_check = ['student_registrations', 'applications', 'students', 'registration_settings']
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        result_tables = [t[0] for t in cursor.fetchall()]
        tables_to_check.extend(result_tables)
        
        for table in tables_to_check:
            try:
                cursor.execute(f"SHOW COLUMNS FROM `{table}` LIKE 'student_id'")
                col = cursor.fetchone()
                if col:
                    col_type = col[1].decode().lower() if isinstance(col[1], bytes) else col[1].lower()
                    output.append(f"Table '{table}' has student_id with type: {col_type}")
                    if 'int' in col_type:
                        output.append(f"  -> Modifying student_id in {table} to VARCHAR(50)")
                        cursor.execute(f"ALTER TABLE `{table}` MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
                
            except Exception as e:
                output.append(f"Error checking/fixing table {table}: {e}")
                
        conn.commit()
        output.append("Database types fixed.")
        
    except Exception as e:
        output.append(f"Critical Error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
    
    with open("fix_output.txt", "w") as f:
        f.write("\n".join(output))

if __name__ == "__main__":
    fix_student_id_type()
