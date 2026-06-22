
from utils import execute_query

def debug_data():
    print("--- FAMILIES DATA ---")
    fams = execute_query("SELECT id, user_id, guardian_name, guardian_phone FROM families ORDER BY id DESC LIMIT 5", fetch=True)
    if fams:
        for f in fams:
            print(f"ID: {f[0]}, UserID: {f[1]}, Name: '{f[2]}', Phone: '{f[3]}'")
    else:
        print("No families found.")

    print("\n--- APPLICATIONS DATA ---")
    apps = execute_query("SELECT id, guardian_name, guardian_phone FROM applications ORDER BY id DESC LIMIT 5", fetch=True)
    if apps:
        for a in apps:
            print(f"ID: {a[0]}, Name: '{a[1]}', Phone: '{a[2]}'")
    else:
        print("No applications found.")

    print("\n--- ATTEMPTING MATCH ---")
    if fams and apps:
        for f in fams:
            g_name = f[2]
            g_phone = f[3]
            if not g_name or not g_phone: continue
            
            print(f"Trying to find students for Family ID {f[0]} (Name='{g_name}', Phone='{g_phone}')")
            
            # Case 1: Name match only
            name_matches = execute_query("SELECT id FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))", (g_name,), fetch=True)
            print(f"  Name match only: {len(name_matches)} matches")
            
            # Case 2: Phone match only
            phone_matches = execute_query("SELECT id FROM applications WHERE TRIM(guardian_phone) = TRIM(%s)", (g_phone,), fetch=True)
            print(f"  Phone match only: {len(phone_matches)} matches")
            
            # Case 3: Both
            both_matches = execute_query("SELECT id FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s)) AND TRIM(guardian_phone) = TRIM(%s)", (g_name, g_phone), fetch=True)
            print(f"  BOTH match: {len(both_matches)} matches")

if __name__ == "__main__":
    debug_data()
