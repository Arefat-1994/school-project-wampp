
from utils import execute_query

def add_registration_column():
    try:
        # multiple queries to handle potential missing column safely
        # We can't use IF NOT EXISTS directly in ADD COLUMN for all MySQL versions easily in one line without procedure
        # so we'll just try to add it and ignore error if it exists, or check first.
        
        # Check if column exists
        cols = execute_query("SHOW COLUMNS FROM applications LIKE 'is_registered'", fetch=True)
        if not cols:
            print("Adding is_registered column...")
            execute_query("ALTER TABLE applications ADD COLUMN is_registered BOOLEAN DEFAULT FALSE")
            print("Column added.")
        else:
            print("Column is_registered already exists.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    add_registration_column()
