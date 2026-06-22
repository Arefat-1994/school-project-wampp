
import mysql.connector
import json

def try_conn(port):
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            port=port,
            connect_timeout=2
        )
        if conn.is_connected():
            cursor = conn.cursor()
            cursor.execute("SHOW DATABASES")
            dbs = [d[0] for d in cursor.fetchall()]
            conn.close()
            return True, dbs
    except Exception as e:
        return False, str(e)
    return False, "Unknown"

results = {}
for p in [3306, 3307]:
    ok, info = try_conn(p)
    results[p] = {"ok": ok, "info": info}

with open("port_test.json", "w") as f:
    json.dump(results, f, indent=4)
