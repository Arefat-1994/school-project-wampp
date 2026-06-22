import mysql.connector
from config import DB_CONFIG

def migrate_to_varchar_semester():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. Update student_registrations
        print("Changing student_registrations.semester to VARCHAR...")
        cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN semester VARCHAR(10)")
        cursor.execute("UPDATE student_registrations SET semester = 'I' WHERE semester = '1' OR semester = 1")
        cursor.execute("UPDATE student_registrations SET semester = 'II' WHERE semester = '2' OR semester = 2")
        
        # 2. Update result tables
        result_tables = [
            "result_kg_o", "result_kg_1", "result_kg_2", "result_kg_3",
            "result_grade_1", "result_grade_2", "result_grade_3", "result_grade_4",
            "result_grade_5", "result_grade_6", "result_grade_7", "result_grade_8",
            "result_grade_9", "result_grade_10",
            "result_grade_11_natural", "result_grade_11_social",
            "result_grade_12_natural", "result_grade_12_social"
        ]
        
        for table in result_tables:
            cursor.execute(f"SHOW TABLES LIKE '{table}'")
            if cursor.fetchone():
                print(f"Standardizing {table} semester...")
                # First ensure column exists
                cursor.execute(f"SHOW COLUMNS FROM {table} LIKE 'semester'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN semester VARCHAR(10) DEFAULT 'I' AFTER academic_year")
                else:
                    cursor.execute(f"ALTER TABLE {table} MODIFY COLUMN semester VARCHAR(10)")
                
                # Migrate data
                cursor.execute(f"UPDATE {table} SET semester = 'I' WHERE semester = '1' OR semester = 1")
                cursor.execute(f"UPDATE {table} SET semester = 'II' WHERE semester = '2' OR semester = 2")
                
                # Check for academic_year column too
                cursor.execute(f"SHOW COLUMNS FROM {table} LIKE 'academic_year'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN academic_year VARCHAR(20) NOT NULL DEFAULT '2025/2026' AFTER student_id")

        # 3. Update registration_settings
        cursor.execute("SHOW TABLES LIKE 'registration_settings'")
        if cursor.fetchone():
            print("Standardizing registration_settings semester...")
            cursor.execute("ALTER TABLE registration_settings MODIFY COLUMN semester VARCHAR(10)")
            cursor.execute("UPDATE registration_settings SET semester = 'I' WHERE semester = '1' OR semester = 1")
            cursor.execute("UPDATE registration_settings SET semester = 'II' WHERE semester = '2' OR semester = 2")

        conn.commit()
        print("Migration and Standardization Complete.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Migration Error: {e}")

if __name__ == "__main__":
    migrate_to_varchar_semester()
