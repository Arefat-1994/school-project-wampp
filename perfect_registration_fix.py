
import mysql.connector
from config import DB_CONFIG, ACADEMIC_YEAR

def perfect_fix():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("Connected to database...")

        # 0. Fix column types (prevent Error 1366)
        print("Fixing column types for student_id...")
        cursor.execute("ALTER TABLE student_registrations MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
        cursor.execute("ALTER TABLE applications MODIFY COLUMN student_id VARCHAR(50)")
        
        # 1. Standardize registration_settings
        print("Standardizing registration_settings...")
        cursor.execute("UPDATE registration_settings SET semester = 'I' WHERE semester = '1'")
        cursor.execute("UPDATE registration_settings SET semester = 'II' WHERE semester = '2'")
        
        # 2. Ensure entries for current year are OPEN (to fix missing button)
        print(f"Opening registration for {ACADEMIC_YEAR}...")
        for sem in ['I', 'II']:
            cursor.execute("SELECT id FROM registration_settings WHERE academic_year = %s AND semester = %s", (ACADEMIC_YEAR, sem))
            if cursor.fetchone():
                cursor.execute("UPDATE registration_settings SET registration_status = 'OPEN' WHERE academic_year = %s AND semester = %s", (ACADEMIC_YEAR, sem))
            else:
                cursor.execute("INSERT INTO registration_settings (academic_year, semester, registration_status) VALUES (%s, %s, 'OPEN')", (ACADEMIC_YEAR, sem))

        # 3. Standardize student_registrations
        print("Standardizing student_registrations...")
        cursor.execute("UPDATE student_registrations SET semester = 'I' WHERE semester = '1'")
        cursor.execute("UPDATE student_registrations SET semester = 'II' WHERE semester = '2'")

        # 4. Standardize all result tables
        print("Checking result tables for semester format...")
        cursor.execute("SHOW TABLES LIKE 'result_%'")
        tables = [t[0] for t in cursor.fetchall()]
        for table in tables:
            try:
                cursor.execute(f"UPDATE `{table}` SET semester = 'I' WHERE semester = '1'")
                cursor.execute(f"UPDATE `{table}` SET semester = 'II' WHERE semester = '2'")
                print(f"  Standardized {table}")
            except Exception as e:
                print(f"  Error standardizing {table}: {e}")

        # 5. Fix potential student_id mismatch
        # Sometimes student_id is stored with leading/trailing spaces or different cases
        print("Cleaning up student IDs...")
        cursor.execute("UPDATE applications SET student_id = TRIM(student_id)")
        cursor.execute("UPDATE student_registrations SET student_id = TRIM(student_id)")
        for table in tables:
            try:
                cursor.execute(f"UPDATE `{table}` SET student_id = TRIM(student_id)")
            except: pass

        conn.commit()
        conn.close()
        print("\n✅ PERFECT FIX COMPLETED!")
        print("Standardized semester formats to 'I' and 'II' across all tables.")
        print("Opened registration window for the current academic year.")
        print("Cleaned up student IDs to ensure matching.")

    except Exception as e:
        print(f"❌ Error during fix: {e}")

if __name__ == "__main__":
    perfect_fix()
