"""
Fix admin password - ensures the admin user exists with the correct hashed password.
Username: admin
Password: admin1234
"""
import mysql.connector
import hashlib

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

SECRET_PEPPER = "sms_secret_pepper_2026"

def hash_password(password):
    return hashlib.sha256((password + SECRET_PEPPER).encode()).hexdigest()

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()

# Check if admin user exists
cursor.execute("SELECT id, username, password, role FROM users WHERE username = 'admin'")
admin = cursor.fetchone()

hashed = hash_password("admin1234")
print(f"Correct hashed password for 'admin1234': {hashed}")

if admin:
    print(f"Admin user found (id={admin[0]}), current role: {admin[3]}")
    print(f"Stored hash:   {admin[2]}")
    print(f"Expected hash: {hashed}")
    
    if admin[2] != hashed:
        print("PASSWORD MISMATCH! Updating password...")
        cursor.execute("UPDATE users SET password = %s, role = 'admin' WHERE username = 'admin'", (hashed,))
        conn.commit()
        print("Admin password updated successfully!")
    else:
        print("Password already correct.")
        
    if admin[3] != 'admin':
        print(f"Role is '{admin[3]}', updating to 'admin'...")
        cursor.execute("UPDATE users SET role = 'admin' WHERE username = 'admin'", )
        conn.commit()
        print("Role updated!")
else:
    print("Admin user NOT found. Creating admin user...")
    cursor.execute(
        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
        ('admin', hashed, 'admin')
    )
    conn.commit()
    print("Admin user created successfully!")

# Verify
cursor.execute("SELECT id, username, password, role FROM users WHERE username = 'admin'")
admin = cursor.fetchone()
print(f"\nVerification: id={admin[0]}, username={admin[1]}, role={admin[3]}")
print(f"Hash matches: {admin[2] == hashed}")

cursor.close()
conn.close()
print("\nDone! You can now login with username: admin, password: admin1234")
