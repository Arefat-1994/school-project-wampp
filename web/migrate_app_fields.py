import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

def update_schema():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Add educational fields to applications table
        cols_to_add = [
            ("last_grade", "VARCHAR(50)"),
            ("previous_gpa", "VARCHAR(20)"),
            ("leaving_year", "INT"),
            ("transfer_reason", "TEXT")
        ]
        
        for col_name, col_type in cols_to_add:
            try:
                cursor.execute(f"ALTER TABLE applications ADD COLUMN {col_name} {col_type}")
                print(f"Added column: {col_name}")
            except Exception as e:
                print(f"Column {col_name} likely already exists or error: {e}")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Schema update complete.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    update_schema()
