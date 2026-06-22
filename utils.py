"""
Utility functions for School Management System
Shared functions for database, file handling, validation, etc.
"""

import mysql.connector
from mysql.connector import Error
import os
import shutil
from datetime import datetime
from tkinter import messagebox
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PIL import Image, ImageTk
import re
from config import DB_CONFIG, UPLOAD_FOLDER, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_DOCUMENT_EXTENSIONS, MAX_FILE_SIZE, GRADE_SCALE, calculate_grade, score_to_grade
import hashlib

# =====================================================
# DATABASE FUNCTIONS
# =====================================================

def create_connection():
    """Create and return a database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Database Connection Error: {e}")
        # messagebox.showerror("Database Error", f"Could not connect to database:\n{e}")
        return None

def ensure_result_columns(cursor, table_name):
    """
    Ensure result tables have the required columns: inserted_by, result_date.
    This is a self-healing mechanism.
    """
    if not table_name.startswith("result_"):
        return

    try:
        cursor.execute(f"SHOW COLUMNS FROM {table_name} LIKE 'inserted_by'")
        if not cursor.fetchone():
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN inserted_by INT")
            
        cursor.execute(f"SHOW COLUMNS FROM {table_name} LIKE 'result_date'")
        if not cursor.fetchone():
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN result_date DATETIME DEFAULT CURRENT_TIMESTAMP")
    except Exception as e:
        print(f"Auto-fix warning for {table_name}: {e}")

def execute_query(query, params=None, fetch=False, fetch_one=False):
    """
    Execute a database query
    
    Args:
        query: SQL query string
        params: Query parameters (tuple)
        fetch: Whether to fetch results
        fetch_one: Whether to fetch only one result
    
    Returns:
        Results if fetch=True, otherwise None
    """
    conn = create_connection()
    if not conn:
        return None
    
    cursor = conn.cursor()
    try:
        # Self-healing: Extract table name from query and check columns if it's a result table
        # Simple heuristic: look for "result_grade_" in the query
        if "result_" in query.lower():
             # Extract likely table names... or just rely on manual scripts. 
             # But for a robust fix for the specific issue the user is facing, let's try to detect.
             # Actually, parsing is hard. Let's just catch the specific error OR run a quick check on known tables?
             # Better: If the query fails with 1054 (Unknown column), try to fix and retry?
             pass

        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchone() if fetch_one else cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.lastrowid
    except mysql.connector.Error as err:
        # AUTO-FIX handler for "Unknown column 'inserted_by'"
        if err.errno == 1054 and "inserted_by" in str(err):
            # AUTO-FIX handler for "Unknown column 'inserted_by'"
            try:
                # Find word starting with result_ but exclude result_date
                # Look for table names like result_grade_1, result_kg_o
                import re
                # Match result_ followed by something that isn't just 'date'
                matches = re.findall(r'\b(result_(?:grade|kg)_[a-z0-9_]+)\b', query.lower())
                
                fixed = False
                for table_name in matches:
                    if table_name == 'result_date': 
                        continue
                    ensure_result_columns(cursor, table_name)
                    fixed = True
                
                if fixed:
                    # Retry query
                    cursor.execute(query, params or ())
                    conn.commit()
                    if fetch:
                        return cursor.fetchone() if fetch_one else cursor.fetchall()
                    return cursor.lastrowid
            except Exception as e:
                print(f"Recovery failed: {e}")

        conn.rollback()
        # Don't show popup for every error to avoid spam loop, but print it
        print(f"Database Error: {err}")
        # messagebox.showerror("Database Error", f"Query failed:\n{err}") 
        return None
    finally:
        cursor.close()
        conn.close()

def get_user_by_username(username):
    """Get user information by username"""
    query = "SELECT * FROM users WHERE username = %s"
    return execute_query(query, (username,), fetch=True, fetch_one=True)

def get_user_by_id(user_id):
    """Get user information by ID"""
    query = "SELECT * FROM users WHERE id = %s"
    return execute_query(query, (user_id,), fetch=True, fetch_one=True)

def create_user(username, password, role):
    """Create a new user account"""
    # Hash the password before storing
    hashed = hash_password(password)
    query = "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)"
    return execute_query(query, (username, hashed, role))

def hash_password(password: str) -> str:
    """Return a sha256 hex digest for the given password string with a secret pepper."""
    if password is None:
        return ''
    # Adding a simple pepper to make it more "realistic" and secure than plain SHA256
    pepper = "sms_secret_pepper_2026"
    return hashlib.sha256((password + pepper).encode('utf-8')).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verify a plain password against a stored sha256 hash."""
    if password is None or hashed is None:
        return False
    # Check both ways in case some are already hashed with the old way (plain SHA256)
    # or if we want to force re-hashing later.
    new_hash = hash_password(password)
    if new_hash == hashed:
        return True
    
    # Fallback for existing plain SHA256 if any (optional, but good for transition)
    old_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    return old_hash == hashed

def update_last_login(user_id):
    """Update user's last login timestamp"""
    query = "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s"
    execute_query(query, (user_id,))

# =====================================================
# FILE HANDLING FUNCTIONS
# =====================================================

def ensure_upload_directory():
    """Ensure upload directory exists"""
    upload_path = os.path.join(os.path.dirname(__file__), UPLOAD_FOLDER)
    os.makedirs(upload_path, exist_ok=True)
    return upload_path

def validate_file_extension(filename, allowed_extensions):
    """Check if file has allowed extension"""
    ext = os.path.splitext(filename)[1].lower()
    return ext in allowed_extensions

def validate_file_size(filepath, max_size=MAX_FILE_SIZE):
    """Check if file size is within limit"""
    return os.path.getsize(filepath) <= max_size

def upload_file(source_path, prefix, allowed_extensions):
    """
    Upload a file to the uploads directory
    
    Args:
        source_path: Source file path
        prefix: Prefix for the filename (e.g., 'student', 'teacher')
        allowed_extensions: Set of allowed file extensions
    
    Returns:
        Absolute path to uploaded file or None if failed
    """
    if not source_path or source_path == "No file selected":
        return None
    
    # Validate extension
    if not validate_file_extension(source_path, allowed_extensions):
        messagebox.showerror("Invalid File", f"File type not allowed. Allowed: {', '.join(allowed_extensions)}")
        return None
    
    # Validate size
    if not validate_file_size(source_path):
        messagebox.showerror("File Too Large", f"File size exceeds {MAX_FILE_SIZE / (1024*1024):.1f}MB limit")
        return None
    
    try:
        # Ensure upload directory exists
        upload_dir = ensure_upload_directory()
        
        # Generate unique filename
        file_ext = os.path.splitext(source_path)[1]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"{prefix}_{timestamp}{file_ext}"
        destination = os.path.join(upload_dir, new_filename)
        
        # Copy file
        shutil.copy2(source_path, destination)
        
        # Return absolute path for reliable access
        return os.path.abspath(destination)
    except Exception as e:
        messagebox.showerror("Upload Error", f"Failed to upload file:\n{e}")
        return None

def load_image_for_display(image_path, max_size=(200, 200)):
    """
    Load and resize image for display in Tkinter
    
    Args:
        image_path: Path to image file
        max_size: Maximum size tuple (width, height)
    
    Returns:
        ImageTk.PhotoImage object or None
    """
    if not image_path or image_path == "None":
        return None
    
    try:
        # Convert to absolute path if relative
        image_path = get_absolute_path(image_path)
        
        if not os.path.exists(image_path):
            return None
        
        img = Image.open(image_path)
        img.thumbnail(max_size)
        return ImageTk.PhotoImage(img)
    except Exception as e:
        print(f"Error loading image: {e}")
        return None

def get_absolute_path(file_path):
    """
    Convert a relative path to an absolute path.
    If the path starts with 'uploads/' or is relative, construct absolute path.
    
    Args:
        file_path: File path (relative or absolute)
    
    Returns:
        Absolute path to the file
    """
    if not file_path:
        return None
    
    # Already absolute
    if os.path.isabs(file_path):
        return file_path
    
    # Relative path - construct absolute path from project directory
    return os.path.join(os.path.dirname(__file__), file_path)

# =====================================================
# VALIDATION FUNCTIONS
# =====================================================

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number (basic validation)"""
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    # Check if it's all digits and reasonable length
    return cleaned.isdigit() and 7 <= len(cleaned) <= 15

def validate_required_fields(fields_dict):
    """
    Validate that required fields are not empty
    
    Args:
        fields_dict: Dictionary of {field_name: field_value}
    
    Returns:
        Tuple (is_valid, error_message)
    """
    empty_fields = [name for name, value in fields_dict.items() if not value or value.strip() == ""]
    
    if empty_fields:
        return False, f"Please fill in required fields: {', '.join(empty_fields)}"
    return True, ""

# =====================================================
# GRADE CALCULATION FUNCTIONS
# =====================================================

def calculate_grade(score):
    """Calculate letter grade and grade point from numerical score"""
    if score is None:
        return None, None
    
    for grade, (min_score, max_score, gp) in GRADE_SCALE.items():
        if min_score <= score <= max_score:
            return grade, gp
    return 'F', 0.0

def calculate_gpa(results):
    """
    Calculate GPA from list of results
    
    Args:
        results: List of tuples (grade_point, credits)
    
    Returns:
        GPA as float
    """
    if not results:
        return 0.0
    
    total_points = sum(gp * credits for gp, credits in results)
    total_credits = sum(credits for _, credits in results)
    
    if total_credits == 0:
        return 0.0
    
    return round(total_points / total_credits, 2)

# =====================================================
# EXPORT FUNCTIONS
# =====================================================

def export_to_excel(data, columns, filename):
    """
    Export data to Excel file
    
    Args:
        data: List of tuples/lists containing row data
        columns: List of column names
        filename: Output filename (will show save dialog)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        from tkinter import filedialog
        
        df = pd.DataFrame(data, columns=columns)
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=filename
        )
        
        if file_path:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("Success", "Data exported to Excel successfully!")
            return True
        return False
    except Exception as e:
        messagebox.showerror("Export Error", f"Failed to export to Excel:\n{e}")
        return False

def export_to_pdf(data, columns, title, filename):
    """
    Export data to PDF file
    
    Args:
        data: List of tuples/lists containing row data
        columns: List of column names
        title: PDF title
        filename: Output filename (will show save dialog)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        from tkinter import filedialog
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=filename
        )
        
        if file_path:
            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            y = height - 50
            
            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(30, y, title)
            y -= 30
            
            # Column headers
            c.setFont("Helvetica-Bold", 10)
            c.drawString(30, y, " | ".join(str(col) for col in columns))
            y -= 20
            
            # Data rows
            c.setFont("Helvetica", 9)
            for row in data:
                if y < 50:
                    c.showPage()
                    y = height - 50
                    c.setFont("Helvetica", 9)
                
                c.drawString(30, y, " | ".join(str(val) for val in row))
                y -= 15
            
            c.save()
            messagebox.showinfo("Success", "Data exported to PDF successfully!")
            return True
        return False
    except Exception as e:
        messagebox.showerror("Export Error", f"Failed to export to PDF:\n{e}")
        return False

def generate_registration_pdf(student_data, filename):
    """
    Generate a formal Student Registration Slip PDF.
    
    Args:
        student_data: Dictionary containing student details
        filename: Output filename
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Header Style
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Heading1'],
            fontSize=18,
            alignment=1, # Center
            spaceAfter=20,
            textColor=colors.darkblue
        )
        
        # Subheader Style
        subheader_style = ParagraphStyle(
            'SubHeader',
            parent=styles['Heading2'],
            fontSize=14,
            alignment=0, # Left
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.black
        )
        
        # Title
        elements.append(Paragraph("Student Registration Slip", header_style))
        elements.append(Paragraph(f"Academic Year: {get_current_academic_year()}", styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Student Info Table
        data_student = [
            ["Student ID:", student_data.get('student_id', 'N/A')],
            ["Full Name:", f"{student_data.get('first_name', '')} {student_data.get('last_name', '')}"],
            ["Grade:", student_data.get('grade', 'N/A')],
            ["Gender:", student_data.get('gender', 'N/A')],
            ["Date of Birth:", str(student_data.get('dob', 'N/A'))],
            ["Registration Date:", datetime.now().strftime("%Y-%m-%d")]
        ]
        
        t_student = Table(data_student, colWidths=[2*inch, 4*inch])
        t_student.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.white),
        ]))
        
        elements.append(Paragraph("Student Information", subheader_style))
        elements.append(t_student)
        elements.append(Spacer(1, 0.2*inch))
        
        # Parent Info
        data_parent = [
            ["Father's Name:", student_data.get('father_name', 'N/A')],
            ["Phone:", student_data.get('father_phone', 'N/A')],
            ["Mother's Name:", student_data.get('mother_name', 'N/A')],
            ["Phone:", student_data.get('mother_phone', 'N/A')],
        ]
        
        t_parent = Table(data_parent, colWidths=[2*inch, 4*inch])
        t_parent.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.whitesmoke),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(Paragraph("Parent / Guardian Info", subheader_style))
        elements.append(t_parent)
        elements.append(Spacer(1, 0.2*inch))

        # Registered Courses
        courses = student_data.get('courses', [])
        if courses:
            elements.append(Paragraph("Registered Courses", subheader_style))
            
            # Header row
            course_data = [["#", "Subject Name", "Level"]]
            for i, c in enumerate(courses, 1):
                # c could be a string or a tuple/list (name, level)
                if isinstance(c, (list, tuple)):
                    course_data.append([str(i), str(c[0]), str(c[1])])
                else:
                    course_data.append([str(i), str(c), ""])
                
            t_courses = Table(course_data, colWidths=[0.5*inch, 4.5*inch, 1.0*inch])
            t_courses.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(t_courses)
            elements.append(Spacer(1, 0.5*inch))
        
        # Footer / Signature
        elements.append(Paragraph("This is an official registration slip. Please keep it for your records.", styles['Italic']))
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph("_" * 40, styles['Normal']))
        elements.append(Paragraph("Registrar Signature", styles['Normal']))
        
        doc.build(elements)
        return True
        
    except ImportError:
        messagebox.showerror("Error", "ReportLab library not installed. Cannot generate PDF.")
        return False
    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate PDF: {e}")
        return False

# =====================================================
# DATE/TIME FUNCTIONS
# =====================================================

def format_date(date_obj, format_str="%Y-%m-%d"):
    """Format date object to string"""
    if date_obj is None:
        return ""
    if isinstance(date_obj, str):
        return date_obj
    return date_obj.strftime(format_str)

def format_datetime(datetime_obj, format_str="%Y-%m-%d %H:%M"):
    """Format datetime object to string"""
    if datetime_obj is None:
        return ""
    if isinstance(datetime_obj, str):
        return datetime_obj
    return datetime_obj.strftime(format_str)

def get_current_academic_year():
    """Get current academic year string (e.g., '2025/2026')"""
    now = datetime.now()
    if now.month >= 9:  # Academic year starts in September
        return f"{now.year}/{now.year + 1}"
    else:
        return f"{now.year - 1}/{now.year}"


def ensure_registration_settings():
    """Ensure `registration_settings` exists and has entries for both semesters of the current year."""
    conn = create_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES LIKE 'registration_settings'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registration_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    academic_year VARCHAR(20) NOT NULL,
                    semester VARCHAR(10) NOT NULL,
                    registration_status ENUM('OPEN', 'CLOSED') DEFAULT 'CLOSED',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_setting (academic_year, semester)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
            """)
            conn.commit()

        # Ensure entries for both semesters of the current academic year
        # Also convert any existing '1'/'2' to 'I'/'II' for consistency
        year = get_current_academic_year()
        cursor.execute("UPDATE registration_settings SET semester = 'I' WHERE semester = '1'")
        cursor.execute("UPDATE registration_settings SET semester = 'II' WHERE semester = '2'")
        conn.commit()

        for sem in ['I', 'II']:
            cursor.execute("SELECT COUNT(*) FROM registration_settings WHERE academic_year = %s AND semester = %s", (year, sem))
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT IGNORE INTO registration_settings (academic_year, semester, registration_status) VALUES (%s, %s, %s)", (year, sem, 'OPEN'))
        
        conn.commit()
        return True
    except Exception:
        if conn:
            conn.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# =====================================================
# ID GENERATION FUNCTIONS
# =====================================================

def generate_student_id():
    """Generate unique student ID"""
    year = datetime.now().year
    # Count existing application records with student_id pattern
    query = "SELECT COUNT(*) FROM applications WHERE student_id LIKE %s"
    result = execute_query(query, (f"STU{year}%",), fetch=True, fetch_one=True)
    count = result[0] if result else 0
    return f"STU{year}{count + 1:04d}"

def generate_teacher_id():
    """Generate unique teacher ID"""
    year = datetime.now().year
    query = "SELECT COUNT(*) FROM teachers WHERE teacher_id LIKE %s"
    result = execute_query(query, (f"TCH{year}%",), fetch=True, fetch_one=True)
    count = result[0] if result else 0
    return f"TCH{year}{count + 1:04d}"

def generate_family_id():
    """Generate unique family ID"""
    year = datetime.now().year
    query = "SELECT COUNT(*) FROM families WHERE family_id LIKE %s"
    result = execute_query(query, (f"FAM{year}%",), fetch=True, fetch_one=True)
    count = result[0] if result else 0
    return f"FAM{year}{count + 1:04d}"

# =====================================================
# UI HELPER FUNCTIONS
# =====================================================

def normalize_grade_to_table(grade_level: str):
    """Normalize a grade_level string into a standardized result table name."""
    if not grade_level:
        return None
    
    # Standardize input: lowercase, replace spaces/hyphens with underscore
    raw = grade_level.lower().strip()
    raw = raw.replace(" ", "_").replace("-", "_")
    raw = re.sub(r'_+', '_', raw) # Collapse multiple underscores
    
    # 1. Handle KG grades - pattern: result_kg_o, result_kg_1, etc.
    if 'kg' in raw:
        # Extract the level (o, 1, 2, 3)
        match = re.search(r'kg_?([o0-9]+)', raw)
        if match:
            level = match.group(1)
            # Normalize '0' to 'o' if needed, but user said result_kg_o
            if level == '0': level = 'o'
            return f"result_kg_{level}"
        return "result_kg_o" # Default fallback for KG

    # 2. Handle Specialized grades (11/12 Natural/Social)
    if '11' in raw or '12' in raw:
        level = '11' if '11' in raw else '12'
        if 'natural' in raw:
            return f"result_grade_{level}_natural"
        if 'social' in raw:
            return f"result_grade_{level}_social"

    # 3. Handle Standard grades - pattern: result_grade_1, result_grade_2, etc.
    # Extract numeric grade
    match = re.search(r'(\d+)', raw)
    if match:
        grade_num = match.group(1)
        return f"result_grade_{grade_num}"
    
    # Final fallback: alphanumeric cleanup
    raw = re.sub(r'^(result_grade_|result_)', '', raw)
    if raw.startswith('grade_'):
        raw = raw[len('grade_'):]
    
    if not raw: return None
    return f"result_grade_{raw}"
def get_cumulative_performance(student_id, academic_year=None):
    """
    Check if a student is eligible for promotion.
    Criteria: Cumulative average of Sem I and Sem II results >= 50%
    """
    # 1. Get current grade (Check registrations first, then applications)
    current_grade = None
    clean_id = student_id.strip()
    alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id
    
    # Try latest registration
    reg_q = "SELECT grade_level FROM student_registrations WHERE (student_id = %s OR student_id = %s) ORDER BY registration_id DESC LIMIT 1"
    reg_res = execute_query(reg_q, (clean_id, alt_id), fetch=True, fetch_one=True)
    if reg_res:
        current_grade = reg_res[0]
    else:
        # Fallback to application
        app_q = "SELECT selected_grade FROM applications WHERE (student_id = %s OR student_id = %s) ORDER BY id DESC LIMIT 1"
        app_res = execute_query(app_q, (clean_id, alt_id), fetch=True, fetch_one=True)
        if app_res:
            current_grade = app_res[0]
    
    if not current_grade: return {'eligible': False, 'reason': 'Student not found'}
    
    table = normalize_grade_to_table(current_grade)
    if not table: return {'eligible': False, 'reason': 'Invalid grade level'}

    # 2. Fetch results for both semesters
    # Strategy: First try the specified academic_year. If no results, try the latest year.
    # Fallback search: Try with and without STU prefix for maximum robustness
    clean_id = student_id.strip()
    alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id
    
    query = f"SELECT subject_name, semester, total FROM `{table}` WHERE (student_id = %s OR student_id = %s) AND total > 0"
    params = [clean_id, alt_id]
    
    # Strategy: First try the specified academic_year.
    if academic_year:
        academic_q = query + " AND academic_year = %s"
        results = execute_query(academic_q, tuple(params + [academic_year]), fetch=True)
    else:
        results = None

    # Aggressive Fallback: If no results for target year (or no year specified), find latest recorded year
    if not results:
        year_q = f"SELECT academic_year FROM `{table}` WHERE (student_id = %s OR student_id = %s) AND total > 0 ORDER BY academic_year DESC LIMIT 1"
        latest_year_res = execute_query(year_q, (clean_id, alt_id), fetch=True, fetch_one=True)
        if latest_year_res:
            latest_year = latest_year_res[0]
            results = execute_query(query + " AND academic_year = %s", tuple(params + [latest_year]), fetch=True)

    if not results: 
        return {'eligible': False, 'average': 0, 'reason': 'No results available'}

    # 3. Process results into subject averages
    subject_scores = {}
    for subj, sem, total in results:
        if subj not in subject_scores:
            subject_scores[subj] = {'I': None, 'II': None}
        norm_sem = 'I' if str(sem) == '1' else ('II' if str(sem) == '2' else sem)
        if norm_sem in ['I', 'II']:
            subject_scores[subj][norm_sem] = float(total)

    subject_averages = []
    has_results = False
    all_finished = True
    
    for subj, s_data in subject_scores.items():
        semester_scores = [v for v in s_data.values() if v is not None]
        if semester_scores:
            has_results = True
            avg = sum(semester_scores) / len(semester_scores)
            subject_averages.append(avg)
            if len(semester_scores) < 2:
                all_finished = False

    if not subject_averages:
        return {'eligible': False, 'average': 0, 'reason': 'No graded subjects'}

    overall_avg = sum(subject_averages) / len(subject_averages)
    is_eligible = overall_avg >= 50.0 and all_finished
    
    reason = "Consistently High" if is_eligible else ("Sem II Pending" if not all_finished else "Average below 50%")
    if is_eligible: reason = "Promotional Eligible"

    return {
        'eligible': is_eligible,
        'average': round(overall_avg, 2),
        'current_grade': current_grade,
        'reason': reason
    }

def process_grade_promotion(student_id, current_grade):
    """Update student to the next grade level"""
    # Extract number from grade (e.g., "Grade 1" -> 1, "9 Natural" -> 9)
    nums = re.findall(r'\d+', current_grade)
    if not nums:
        return False, "Could not determine next grade numerically."
    
    current_num = int(nums[0])
    next_num = current_num + 1
    
    # Simple replacement: "Grade 1" -> "Grade 2"
    next_grade = current_grade.replace(str(current_num), str(next_num))
    
    try:
        # 1. Update applications table
        execute_query("UPDATE applications SET selected_grade = %s, application_status = 'Approved' WHERE student_id = %s", (next_grade, student_id))
        
        # 2. Get student details for registration
        q = "SELECT first_name, last_name, gender FROM applications WHERE student_id = %s"
        s = execute_query(q, (student_id,), fetch=True, fetch_one=True)
        
        if s:
            from config import ACADEMIC_YEAR
            # Note: Ideally, promotion moves them to the NEXT academic year if it's the end of the year.
            # But the user said "update automatically", so we'll register them for the next grade in the current system context.
            execute_query("""
                INSERT INTO student_registrations (student_id, first_name, last_name, gender, grade_level, academic_year, semester, registration_status)
                VALUES (%s, %s, %s, %s, %s, %s, 'I', 'Registered')
                ON DUPLICATE KEY UPDATE grade_level = %s, semester = 'I'
            """, (student_id, s[0], s[1], s[2], next_grade, ACADEMIC_YEAR, next_grade))
            
            return True, next_grade
        return False, "Student data not found during promotion."
    except Exception as e:
        return False, f"Promotion failed: {e}"

def center_window(window, width, height):
    """Center a window on the screen"""
    window.update_idletasks()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

def clear_entries(*entries):
    """Clear multiple entry widgets"""
    for entry in entries:
        if hasattr(entry, 'delete'):
            entry.delete(0, 'end')
        elif hasattr(entry, 'set'):
            entry.set('')
