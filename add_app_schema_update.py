import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

def migrate():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # List of columns provided by user + types + default logic
    columns = [
        ('student_id', 'VARCHAR(50)'),
        ('first_name', 'VARCHAR(100)'),
        ('last_name', 'VARCHAR(100)'),
        ('date_of_birth', 'DATE'),
        ('gender', "ENUM('Male', 'Female')"),
        ('nationality', 'VARCHAR(100)'),
        ('email', 'VARCHAR(150)'),
        ('phone', 'VARCHAR(20)'),
        ('address', 'VARCHAR(255)'),
        ('city', 'VARCHAR(100)'),
        ('state', 'VARCHAR(100)'),
        ('postal_code', 'VARCHAR(20)'),
        ('father_name', 'VARCHAR(100)'),
        ('father_occupation', 'VARCHAR(100)'),
        ('father_phone', 'VARCHAR(20)'),
        ('father_email', 'VARCHAR(150)'),
        ('mother_name', 'VARCHAR(100)'),
        ('mother_occupation', 'VARCHAR(100)'),
        ('mother_phone', 'VARCHAR(20)'),
        ('mother_email', 'VARCHAR(150)'),
        ('guardian_name', 'VARCHAR(100)'),
        ('guardian_relation', 'VARCHAR(50)'),
        ('guardian_phone', 'VARCHAR(20)'),
        ('guardian_email', 'VARCHAR(150)'),
        ('application_status', "VARCHAR(50) DEFAULT 'Draft'"), # Using new name
        ('is_locked', 'BOOLEAN DEFAULT FALSE'),
        ('locked_at', 'TIMESTAMP NULL'),
        ('submitted_at', 'TIMESTAMP NULL'),
        ('student_photo_path', 'VARCHAR(500)'),
        ('father_photo_path', 'VARCHAR(500)'),
        ('mother_photo_path', 'VARCHAR(500)'),
        ('student_id_path', 'VARCHAR(500)'),
        ('grade_certificate_path', 'VARCHAR(500)'),
        ('selected_grade', 'VARCHAR(50)'),
        ('reviewed_by', 'INT'), # Admin user id
        ('reviewed_at', 'TIMESTAMP NULL'),
        ('review_notes', 'TEXT'),
        ('academic_year', 'VARCHAR(20)'),
        ('previous_school_name', 'VARCHAR(200)') # Added per logic request
    ]
    
    # 1. Add columns strictly
    for col_name, col_type in columns:
        try:
            cursor.execute(f"ALTER TABLE applications ADD COLUMN {col_name} {col_type}")
            print(f"Added column: {col_name}")
        except mysql.connector.Error as err:
            if err.errno == 1060: # Column already exists
                print(f"Column {col_name} already exists. Attempting type modification.")
                try:
                    cursor.execute(f"ALTER TABLE applications MODIFY COLUMN {col_name} {col_type}")
                    print(f"Modified column: {col_name}")
                except Exception as e:
                    print(f"Failed to modify {col_name}: {e}")
            else:
                print(f"Error adding {col_name}: {err}")

    # 2. Add foreign key for reviewed_by if needed (optional)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()
