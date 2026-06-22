import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

def dump_schema():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("DESCRIBE applications")
    rows = cursor.fetchall()
    with open('app_schema.txt', 'w') as f:
        for row in rows:
            f.write(f"{row[0]} {row[1]}\n")
    conn.close()

if __name__ == "__main__":
    dump_schema()
