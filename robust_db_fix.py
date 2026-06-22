import mysql.connector
from config import DB_CONFIG

def robust_fix():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Ensure teachers table has grade and subject
        try:
            cursor.execute("ALTER TABLE teachers ADD COLUMN grade VARCHAR(50) DEFAULT 'General'")
            print("Added grade column")
        except:
            print("Grade column might already exist")
            
        try:
            cursor.execute("ALTER TABLE teachers ADD COLUMN subject VARCHAR(100) DEFAULT 'All'")
            print("Added subject column")
        except:
            print("Subject column might already exist")

        try:
            cursor.execute("ALTER TABLE teachers ADD COLUMN hire_date DATE")
            print("Added hire_date column")
        except:
            pass

        try:
            cursor.execute("ALTER TABLE teachers ADD COLUMN profile_picture VARCHAR(500)")
            print("Added profile_picture column")
        except:
            pass
            
        conn.commit()
        print("Success")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    robust_fix()
