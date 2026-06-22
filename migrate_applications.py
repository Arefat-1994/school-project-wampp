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
    
    columns = [
        ('grandfather_name', 'VARCHAR(100)'),
        ('ref_id', 'VARCHAR(50)'),
        ('dept_id', 'VARCHAR(50)'),
        ('place_of_birth', 'VARCHAR(100)'),
        ('nationality', 'VARCHAR(100)'),
        ('mother_tongue', 'VARCHAR(100)'),
        ('national_id', 'VARCHAR(100)'),
        ('health_status', 'VARCHAR(100)'),
        ('marital_status', 'VARCHAR(50)'),
        ('citizenship', 'VARCHAR(100)'),
        ('country', 'VARCHAR(100)'),
        ('kebele', 'VARCHAR(50)'),
        ('house_no', 'VARCHAR(50)'),
        ('woreda', 'VARCHAR(100)'),
        ('economical_status', 'VARCHAR(100)'),
        ('area_type', 'VARCHAR(100)'),
        ('tin_number', 'VARCHAR(100)'),
        ('account_number', 'VARCHAR(100)'),
        ('photo_path', 'VARCHAR(500)'),
        ('transcript_path', 'VARCHAR(500)'),
        ('certificate_path', 'VARCHAR(500)')
    ]
    
    for col_name, col_type in columns:
        try:
            cursor.execute(f"ALTER TABLE applications ADD COLUMN {col_name} {col_type}")
            print(f"Added column: {col_name}")
        except mysql.connector.Error as err:
            if err.errno == 1060: # Column already exists
                print(f"Column {col_name} already exists.")
            else:
                print(f"Error adding {col_name}: {err}")
                
    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()
