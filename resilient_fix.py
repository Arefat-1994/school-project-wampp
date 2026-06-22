import mysql.connector
from config import DB_CONFIG

def fix_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Fix registration_settings
        print("Fixing registration_settings...")
        try:
            cursor.execute("ALTER TABLE registration_settings MODIFY COLUMN grade_level VARCHAR(50) NULL")
        except: pass
        
        columns_to_add = {
            'registration_settings': [
                ('registration_status', 'ENUM("OPEN", "CLOSED") DEFAULT "CLOSED"'),
                ('academic_year', 'VARCHAR(20)'),
                ('semester', 'VARCHAR(10)')
            ],
            'applications': [
                ('academic_year', 'VARCHAR(20)')
            ]
        }
        
        for table, cols in columns_to_add.items():
            for col_name, col_def in cols:
                try:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}")
                    print(f"Added {col_name} to {table}")
                except mysql.connector.Error as err:
                    if err.errno == 1060: # Duplicate column name
                        print(f"Column {col_name} already exists in {table}")
                    else:
                        print(f"Error adding {col_name} to {table}: {err}")

        # 2. Fix all result tables
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        result_tables = [t[0] for t in cursor.fetchall()]
        
        for tname in result_tables:
            # Add semester
            try:
                cursor.execute(f"ALTER TABLE {tname} ADD COLUMN semester ENUM('I', 'II') NOT NULL DEFAULT 'I'")
                print(f"Added semester to {tname}")
            except mysql.connector.Error as err:
                if err.errno == 1060:
                    cursor.execute(f"ALTER TABLE {tname} MODIFY COLUMN semester ENUM('I', 'II') NOT NULL")
                    print(f"Verified/Modified semester in {tname}")
                else:
                    print(f"Error fixing semester in {tname}: {err}")
            
            # Add student_id
            try:
                cursor.execute(f"ALTER TABLE {tname} ADD COLUMN student_id INT NOT NULL")
                print(f"Added student_id to {tname}")
            except mysql.connector.Error as err:
                if err.errno == 1060:
                    cursor.execute(f"ALTER TABLE {tname} MODIFY COLUMN student_id INT NOT NULL")
                    print(f"Verified/Modified student_id in {tname}")
                else:
                    print(f"Error fixing student_id in {tname}: {err}")

        conn.commit()
        print("Success! Database should be correctly structured now.")
        
    except Exception as e:
        print(f"Critical Failure: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    fix_db()
