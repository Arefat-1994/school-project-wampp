
import sys
import traceback
sys.path.append('.')

def test_import(module_name):
    print(f"Testing import: {module_name} ...", end=" ")
    try:
        __import__(module_name)
        print("OK")
    except Exception:
        print("FAIL")
        traceback.print_exc()

print("--- START IMPORT TEST ---")
test_import('config')
test_import('utils')
test_import('family_dashboard')
test_import('family_progress')
test_import('family_results')
test_import('family_profile')
test_import('family_submission')
print("--- END IMPORT TEST ---")
