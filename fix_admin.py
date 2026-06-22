import mysql.connector
import hashlib

conn = mysql.connector.connect(host='localhost', database='school', user='root', password='', port=3307, charset='utf8mb4', collation='utf8mb4_general_ci')
cursor = conn.cursor()

pepper = "sms_secret_pepper_2026"
correct_hash = hashlib.sha256(("admin1234" + pepper).encode()).hexdigest()
print("Correct hash:", correct_hash)

cursor.execute("SELECT password FROM users WHERE username = 'admin'")
row = cursor.fetchone()
if row:
    print("Stored hash: ", row[0])
    print("Match:", row[0] == correct_hash)
    if row[0] != correct_hash:
        cursor.execute("UPDATE users SET password = %s WHERE username = 'admin'", (correct_hash,))
        conn.commit()
        print("UPDATED! Admin password fixed.")
    else:
        print("Already correct.")
else:
    print("No admin user found!")

cursor.close()
conn.close()
