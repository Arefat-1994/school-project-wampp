"""
Verification Script - Promotion Logic & History
Simulates a student with results in Semester I and II and checks promotion eligibility.
"""

from utils import execute_query, get_cumulative_performance, process_grade_promotion, normalize_grade_to_table
from config import ACADEMIC_YEAR
import sys

def verify():
    print(f"--- Verification for Academic Year {ACADEMIC_YEAR} ---")
    
    # 1. Setup a test student if one doesn't exist with enough data
    # We'll use STU20250001 or find any student with results
    student_q = "SELECT student_id, selected_grade FROM applications WHERE student_id IS NOT NULL LIMIT 1"
    student = execute_query(student_q, fetch=True, fetch_one=True)
    
    if not student:
        print("❌ No students found in database. Please run the app and apply first.")
        return

    student_id = student[0]
    current_grade = student[1]
    print(f"Testing with Student: {student_id} (Grade: {current_grade})")
    
    # 2. Check normalization
    table = normalize_grade_to_table(current_grade)
    print(f"Table Normalization: {current_grade} -> {table}")
    
    # 3. Insert mock results if none exist to force eligibility
    # Subject: Math, Sem I: 80, Sem II: 70 -> Avg: 75%
    try:
        # Check if table exists
        execute_query(f"CREATE TABLE IF NOT EXISTS `{table}` LIKE result_grade_1") # fallback if missing
    except: pass
    
    print("Inserting mock results for Semester I and II...")
    execute_query(f"DELETE FROM `{table}` WHERE student_id = %s", (student_id,))
    
    mock_results = [
        (student_id, 'Mathematics', 'I', 20, 45, 10, 10, 85, ACADEMIC_YEAR),
        (student_id, 'Mathematics', 'II', 15, 30, 15, 15, 75, ACADEMIC_YEAR)
    ]
    
    for r in mock_results:
        q = f"INSERT INTO `{table}` (student_id, subject_name, semester, mid, final, assignment, quiz, total, academic_year) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
        execute_query(q, r)
    
    # 4. Test Eligibility Logic
    print("Testing Eligibility Logic...")
    perf = get_cumulative_performance(student_id, ACADEMIC_YEAR)
    print(f"Eligibility Result: {perf}")
    
    if perf['eligible'] and perf['average'] == 80.0:
        print("✅ Promotion Eligibility Logic PASSED")
    else:
        print(f"❌ Promotion Eligibility Logic FAILED (Expected 80.0%, got {perf.get('average')})")

    # 5. Test Promotion Process
    print("Testing Promotion Process...")
    success, next_grade = process_grade_promotion(student_id, current_grade)
    
    if success:
        print(f"✅ Promotion Process PASSED. Student moved to {next_grade}")
        # Verify DB
        new_grade_q = "SELECT selected_grade FROM applications WHERE student_id = %s"
        new_grade = execute_query(new_grade_q, (student_id,), fetch=True, fetch_one=True)[0]
        
        reg_q = "SELECT grade_level FROM student_registrations WHERE student_id = %s AND semester = 'I' ORDER BY registration_id DESC LIMIT 1"
        reg_grade = execute_query(reg_q, (student_id,), fetch=True, fetch_one=True)[0]
        
        if new_grade == next_grade and reg_grade == next_grade:
            print("✅ Database Integrity PASSED")
        else:
            print(f"❌ Database Integrity FAILED (App Grade: {new_grade}, Reg Grade: {reg_grade})")
    else:
        print(f"❌ Promotion Process FAILED: {next_grade}")

if __name__ == "__main__":
    verify()
