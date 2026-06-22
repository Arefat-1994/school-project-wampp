import mysql.connector
from config import DB_CONFIG

def run():
    with open("migration_log.txt", "w") as log:
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            
            log.write("Migrating registrations...\n")
            cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN semester VARCHAR(10)")
            cursor.execute("UPDATE student_registrations SET semester = 'I' WHERE semester IN ('1', 1)")
            cursor.execute("UPDATE student_registrations SET semester = 'II' WHERE semester IN ('2', 2)")
            
            # Key example table
            log.write("Migrating result_grade_1...\n")
            cursor.execute("SHOW TABLES LIKE 'result_grade_1'")
            if cursor.fetchone():
                cursor.execute("ALTER TABLE result_grade_1 MODIFY COLUMN semester VARCHAR(10)")
                cursor.execute("UPDATE result_grade_1 SET semester = 'I' WHERE semester IN ('1', 1)")
                cursor.execute("UPDATE result_grade_1 SET semester = 'II' WHERE semester IN ('2', 2)")
            
            conn.commit()
            log.write("DONE SUCCESS\n")
        except Exception as e:
            log.write(f"ERROR: {e}\n")

if __name__ == "__main__":
    run()
