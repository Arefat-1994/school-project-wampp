import mysql.connector
from mysql.connector import Error

# Test database connection
try:
    conn = mysql.connector.connect(
        host='localhost',
        database='school',
        user='root',
        password='',
        port=3307,
        charset="utf8mb4",
        collation="utf8mb4_general_ci"
    )
    
    if conn.is_connected():
        print("✅ Database connection successful!")
        
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Tables found: {[table[0] for table in tables]}")
        
        # Check if required tables exist
        required_tables = ['users', 'cs', 'lecturer']
        existing_tables = [table[0] for table in tables]
        
        for table in required_tables:
            if table in existing_tables:
                print(f"✅ Table '{table}' exists")
            else:
                print(f"❌ Table '{table}' missing")
        
        cursor.close()
        conn.close()
        
except Error as e:
    print(f"❌ Database connection failed: {e}")
    print("\n🔧 Troubleshooting tips:")
    print("1. Make sure XAMPP MySQL service is running")
    print("2. Check if port 3307 is correct")
    print("3. Verify 'school' database exists")
    print("4. Check if MySQL is accessible without password")