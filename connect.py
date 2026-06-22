import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="students",
        port=3307,
        charset="utf8mb4",
        collation="utf8mb4_general_ci"
    )

    if conn.is_connected():
        print("Database connection successful!")

except mysql.connector.Error as e:
    print("Database connection failed!")
    print("Error:", e)

finally:
    if 'conn' in locals() and conn.is_connected():
        conn.close()
        print("Database connection closed.")
