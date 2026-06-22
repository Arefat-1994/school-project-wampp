
from utils import execute_query

def debug_data():
    with open("debug_output.txt", "w") as f_out:
        f_out.write("--- FAMILIES DATA ---\n")
        fams = execute_query("SELECT id, user_id, guardian_name, guardian_phone FROM families ORDER BY id DESC LIMIT 5", fetch=True)
        if fams:
            for f in fams:
                f_out.write(f"ID: {f[0]}, UserID: {f[1]}, Name: '{f[2]}', Phone: '{f[3]}'\n")
        else:
            f_out.write("No families found.\n")

        f_out.write("\n--- APPLICATIONS DATA ---\n")
        apps = execute_query("SELECT id, guardian_name, guardian_phone FROM applications ORDER BY id DESC LIMIT 5", fetch=True)
        if apps:
            for a in apps:
                f_out.write(f"ID: {a[0]}, Name: '{a[1]}', Phone: '{a[2]}'\n")
        else:
            f_out.write("No applications found.\n")

        f_out.write("\n--- ATTEMPTING MATCH ---\n")
        if fams and apps:
            for f in fams:
                g_name = f[2]
                g_phone = f[3]
                if not g_name or not g_phone: continue
                
                f_out.write(f"Trying to find students for Family ID {f[0]} (Name='{g_name}', Phone='{g_phone}')\n")
                
                # Case 1: Name match only
                name_matches = execute_query("SELECT id FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))", (g_name,), fetch=True)
                f_out.write(f"  Name match only: {len(name_matches) if name_matches else 0} matches\n")
                
                # Case 2: Phone match only
                phone_matches = execute_query("SELECT id FROM applications WHERE TRIM(guardian_phone) = TRIM(%s)", (g_phone,), fetch=True)
                f_out.write(f"  Phone match only: {len(phone_matches) if phone_matches else 0} matches\n")
                
                # Case 3: Both
                both_matches = execute_query("SELECT id FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s)) AND TRIM(guardian_phone) = TRIM(%s)", (g_name, g_phone), fetch=True)
                f_out.write(f"  BOTH match: {len(both_matches) if both_matches else 0} matches\n")

if __name__ == "__main__":
    debug_data()
