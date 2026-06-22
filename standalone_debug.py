
import mysql.connector
import re

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

def debug():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        with open("standalone_debug.txt", "w", encoding='utf-8') as f:
            f.write("--- APPLICATIONS COLUMNS ---\n")
            cursor.execute("SHOW COLUMNS FROM applications")
            cols = cursor.fetchall()
            col_names = [c[0] for c in cols]
            f.write(str(col_names) + "\n")
            
            f.write("\n--- FAMILIES DATA (LAST 1) ---\n")
            cursor.execute("SELECT id, user_id, guardian_name, guardian_phone FROM families ORDER BY id DESC LIMIT 1")
            fam = cursor.fetchone()
            if fam:
                f.write(f"ID: {fam[0]}, UID: {fam[1]}, Name: '{fam[2]}', Phone: '{fam[3]}'\n")
                
                g_name = fam[2]
                g_phone = fam[3]
                clean_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(g_phone))
                
                f.write(f"\nSearching for applications with Name='%{g_name}%'...\n")
                cursor.execute("SELECT id, guardian_name, guardian_phone, father_name, father_phone, mother_name, mother_phone FROM applications WHERE LOWER(guardian_name) LIKE %s", (f"%{g_name.lower()}%",))
                apps = cursor.fetchall()
                if apps:
                    for app in apps:
                        f.write(f"Match: {app}\n")
                        # Try to match phones
                        for i in [2, 4, 6]: # guardian_phone, father_phone, mother_phone
                            val = app[i]
                            if val:
                                c_val = re.sub(r'[\s\-\.\(\)\+]', '', str(val))
                                f.write(f"  Field {i} clean: '{c_val}' vs search: '{clean_phone}' -> {c_val == clean_phone}\n")
                else:
                    f.write("No name match found for " + g_name + "\n")
            else:
                f.write("No families found.\n")
                
        conn.close()
    except Exception as e:
        with open("standalone_debug.txt", "w") as f:
            f.write("CRASH: " + str(e))

if __name__ == "__main__":
    debug()
