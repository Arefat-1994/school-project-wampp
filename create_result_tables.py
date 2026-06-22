import mysql.connector
import re

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307
}

ALL_GRADES = [
    'KG O', 'KG 1', 'KG 2', 'KG 3',
    'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4',
    'Grade 5', 'Grade 6', 'Grade 7', 'Grade 8',
    'Grade 9', 'Grade 10',
    'Grade 11 Natural', 'Grade 11 Social',
    'Grade 12 Natural', 'Grade 12 Social'
]

def normalize_grade_to_table(grade_level):
    if not grade_level:
        return None
    g = grade_level.strip().lower()
    g = g.replace('grade ', '').replace('kg-', 'kg_').replace('kg ', 'kg_').replace(' ', '_')
    
    if g in ('o', 'kg_o', 'kgo'):
        return 'result_kg_o'
    elif g in ('kg1', 'kg_1'):
        return 'result_kg_1'
    elif g in ('kg2', 'kg_2'):
        return 'result_kg_2'
    elif g in ('kg3', 'kg_3'):
        return 'result_kg_3'
    elif g in ('11_natural', '11natural', 'grade_11_natural'):
        return 'result_grade_11_natural'
    elif g in ('11_social', '11social', 'grade_11_social'):
        return 'result_grade_11_social'
    elif g in ('12_natural', '12natural', 'grade_12_natural'):
        return 'result_grade_12_natural'
    elif g in ('12_social', '12social', 'grade_12_social'):
        return 'result_grade_12_social'
    else:
        m = re.search(r'(\d+)', g)
        if m:
            return f'result_grade_{m.group(1)}'
    return None

def create_tables():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    for grade in ALL_GRADES:
        table_name = normalize_grade_to_table(grade)
        if not table_name:
            print(f"Skipping invalid grade: {grade}")
            continue
            
        print(f"Creating/Updating table: {table_name}")
        
        # User requested attributes:
        # result_id, subject_name, mid, final, assignment, quiz, total, semester, student_id, result_date, academic_year, inserted_by
        
        query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            result_id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(50) NOT NULL,
            subject_name VARCHAR(100) NOT NULL,
            mid DECIMAL(5, 2) DEFAULT 0.00,
            final DECIMAL(5, 2) DEFAULT 0.00,
            assignment DECIMAL(5, 2) DEFAULT 0.00,
            quiz DECIMAL(5, 2) DEFAULT 0.00,
            total DECIMAL(5, 2) DEFAULT 0.00,
            semester VARCHAR(10) NOT NULL,
            academic_year VARCHAR(20) NOT NULL,
            result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            inserted_by VARCHAR(100),
            INDEX (student_id),
            INDEX (academic_year),
            INDEX (semester)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        try:
            cursor.execute(query)
            print(f"Table {table_name} ensures.")
        except mysql.connector.Error as err:
            print(f"Error creating {table_name}: {err}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
