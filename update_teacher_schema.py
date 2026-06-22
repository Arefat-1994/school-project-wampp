import mysql.connector
from config import DB_CONFIG

def update_teacher_schema():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("Updating 'teachers' table schema...")
    
    # Columns to ensure exist:
    # grade VARCHAR(20), subject VARCHAR(100), hire_date DATE, 
    # date_of_birth DATE, gender ENUM, profile_picture VARCHAR(255)
    
    columns_to_add = [
        ("grade", "VARCHAR(20) NOT NULL DEFAULT 'General'"),
        ("subject", "VARCHAR(100) NOT NULL DEFAULT 'All'"),
        ("hire_date", "DATE"),
        ("date_of_birth", "DATE"),
        ("gender", "ENUM('Male','Female') NOT NULL DEFAULT 'Male'"),
        ("profile_picture", "VARCHAR(255)"),
        ("status", "ENUM('Active','Inactive') DEFAULT 'Active'") # Ensure status is enum
    ]
    
    # Check existing columns
    cursor.execute("SHOW COLUMNS FROM teachers")
    existing_cols = [c[0] for c in cursor.fetchall()]
    
    for col_name, col_def in columns_to_add:
        if col_name not in existing_cols:
            print(f"Adding '{col_name}'...")
            try:
                cursor.execute(f"ALTER TABLE teachers ADD COLUMN {col_name} {col_def}")
            except Exception as e:
                print(f"Error adding {col_name}: {e}")
        else:
            print(f"Column '{col_name}' already exists.")
            
            # Special check for ENUMs or Types if needed, but ADD COLUMN IF NOT EXISTS logic
            # via python check is usually safer than blind ALTER.
            
    conn.commit()
    cursor.close()
    conn.close()
    print("Teacher Schema Update Complete.")

if __name__ == "__main__":
    update_teacher_schema()
