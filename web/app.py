"""
School Management System - Flask Web Application
Full-stack web conversion of Tkinter desktop app
"""

import os
import sys
import hashlib
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, send_from_directory, g
)

import mysql.connector
from mysql.connector import Error

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)

DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307,
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_general_ci'
}

ACADEMIC_YEAR = "2025/2026"
CURRENT_SEMESTER = 1
SECRET_PEPPER = "sms_secret_pepper_2026"

GRADE_SCALE = {
    'A+': (90, 100, 4.0), 'A': (85, 89, 4.0), 'A-': (80, 84, 3.7),
    'B+': (75, 79, 3.3), 'B': (70, 74, 3.0), 'B-': (65, 69, 2.7),
    'C+': (60, 64, 2.3), 'C': (50, 59, 2.0), 'C-': (45, 49, 1.7),
    'D': (40, 44, 1.0), 'F': (0, 39, 0.0)
}

UPLOAD_FOLDER = os.path.join(PARENT_DIR, 'uploads')

# ---------------------------------------------------------------------------
# Flask App
# ---------------------------------------------------------------------------

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))
app.secret_key = 'sms_flask_secret_key_2026_super_secure'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

# ---------------------------------------------------------------------------
# Database Helpers
# ---------------------------------------------------------------------------

def get_db():
    """Get a database connection, creating one if needed."""
    if 'db' not in g:
        try:
            g.db = mysql.connector.connect(**DB_CONFIG)
        except Error as e:
            print(f"Database error: {e}")
            return None
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop('db', None)
    if db is not None and db.is_connected():
        db.close()

def execute_query(query, params=None, fetch=False, fetch_one=False):
    """Execute a database query."""
    conn = get_db()
    if not conn:
        return [] if fetch else None
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        if fetch:
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
            cursor.close()
            return result if result else (None if fetch_one else [])
        else:
            conn.commit()
            last_id = cursor.lastrowid
            cursor.close()
            return last_id
    except Error as e:
        print(f"Query error: {e}\nQuery: {query}\nParams: {params}")
        try:
            conn.rollback()
        except:
            pass
        return [] if fetch else None

def execute_query_dict(query, params=None, fetch_one=False):
    """Execute query and return results as list of dicts."""
    conn = get_db()
    if not conn:
        return None if fetch_one else []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch_one:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
        cursor.close()
        return result if result else (None if fetch_one else [])
    except Error as e:
        print(f"Query error: {e}")
        return None if fetch_one else []


# ---------------------------------------------------------------------------
# Auth Helpers
# ---------------------------------------------------------------------------

def hash_password(password):
    return hashlib.sha256((password + SECRET_PEPPER).encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in first.', 'warning')
                return redirect(url_for('login'))
            if session.get('role') not in roles:
                flash('Access denied.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ---------------------------------------------------------------------------
# Grade Helpers
# ---------------------------------------------------------------------------

def calculate_grade(score):
    if score is None:
        return 'N/A', 0.0
    try:
        score = float(score)
    except:
        return 'F', 0.0
    for grade, (mn, mx, gp) in GRADE_SCALE.items():
        if mn <= score <= mx:
            return grade, gp
    return 'F', 0.0

def normalize_grade_to_table(grade_level):
    """Convert grade level string to result table name."""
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
        # Try pure number
        import re
        m = re.search(r'(\d+)', g)
        if m:
            return f'result_grade_{m.group(1)}'
    return None

def grade_to_subject_table(grade_level):
    """Convert grade level to subject table name."""
    if not grade_level:
        return None
    g = grade_level.strip().lower().replace('grade ', '').replace('kg-', 'kg_').replace('kg ', 'kg_').replace(' ', '_')
    if g in ('o', 'kg_o', 'kgo'):
        return 'kg_o'
    elif g in ('kg1', 'kg_1'):
        return 'kg_1'
    elif g in ('kg2', 'kg_2'):
        return 'kg_2'
    elif g in ('kg3', 'kg_3'):
        return 'kg_3'
    elif g in ('11_natural', '11natural', 'grade_11_natural'):
        return 'grade_11_natural'
    elif g in ('11_social', '11social', 'grade_11_social'):
        return 'grade_11_social'
    elif g in ('12_natural', '12natural', 'grade_12_natural'):
        return 'grade_12_natural'
    elif g in ('12_social', '12social', 'grade_12_social'):
        return 'grade_12_social'
    else:
        import re
        m = re.search(r'(\d+)', g)
        if m:
            return f'grade_{m.group(1)}'
    return None


# ---------------------------------------------------------------------------
# Context Processors
# ---------------------------------------------------------------------------

@app.context_processor
def inject_globals():
    return {
        'academic_year': ACADEMIC_YEAR,
        'current_semester': CURRENT_SEMESTER,
        'current_user': session.get('username'),
        'current_role': session.get('role'),
        'current_year': datetime.now().year
    }


# ---------------------------------------------------------------------------
# Auth Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Please enter username and password.', 'warning')
            return render_template('login.html')

        user = execute_query(
            "SELECT id, username, password, role FROM users WHERE username = %s",
            (username,), fetch=True, fetch_one=True
        )

        if user and verify_password(password, user[2]):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]
            # Update last login
            execute_query("UPDATE users SET last_login = NOW() WHERE id = %s", (user[0],))
            flash(f'Welcome, {user[1]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        role = request.form.get('role', '').strip()

        if not all([username, password, confirm, role]):
            flash('All fields are required.', 'warning')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        if role not in ['student', 'teacher', 'family']:
            flash('Invalid role selected.', 'danger')
            return render_template('register.html')

        # Check existing
        existing = execute_query(
            "SELECT id FROM users WHERE username = %s", (username,),
            fetch=True, fetch_one=True
        )
        if existing:
            flash('Username already exists.', 'danger')
            return render_template('register.html')

        hashed = hash_password(password)
        user_id = execute_query(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, hashed, role)
        )
        if user_id:
            flash('Account created! You can now log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Try again.', 'danger')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ---------------------------------------------------------------------------
# Dashboard Router
# ---------------------------------------------------------------------------

@app.route('/dashboard')
@login_required
def dashboard():
    role = session.get('role')
    if role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif role == 'student':
        return redirect(url_for('student_dashboard'))
    elif role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    elif role == 'family':
        return redirect(url_for('family_dashboard'))
    flash('Unknown role.', 'danger')
    return redirect(url_for('login'))


# ---------------------------------------------------------------------------
# ADMIN ROUTES
# ---------------------------------------------------------------------------

@app.route('/admin')
@role_required('admin')
def admin_dashboard():
    stats = {}
    stats['total_students'] = (execute_query("SELECT COUNT(*) FROM student_registrations", fetch=True, fetch_one=True) or [0])[0]
    stats['total_teachers'] = (execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True) or [0])[0]
    stats['total_families'] = (execute_query("SELECT COUNT(*) FROM families", fetch=True, fetch_one=True) or [0])[0]
    stats['pending_apps'] = (execute_query("SELECT COUNT(*) FROM applications WHERE status='Submitted'", fetch=True, fetch_one=True) or [0])[0]
    stats['total_users'] = (execute_query("SELECT COUNT(*) FROM users", fetch=True, fetch_one=True) or [0])[0]
    stats['active_teachers'] = (execute_query("SELECT COUNT(*) FROM teachers WHERE status='Active'", fetch=True, fetch_one=True) or [0])[0]

    # Recent activity
    recent_apps = execute_query_dict(
        "SELECT * FROM applications ORDER BY created_at DESC LIMIT 5"
    )
    announcements = execute_query_dict(
        "SELECT * FROM announcements ORDER BY created_at DESC LIMIT 5"
    )

    return render_template('admin/dashboard.html', stats=stats,
                           recent_apps=recent_apps, announcements=announcements)


# --- Admin Students ---
@app.route('/admin/students')
@role_required('admin')
def admin_students():
    students = execute_query_dict("""
        SELECT sr.*, a.status as app_status
        FROM student_registrations sr
        LEFT JOIN applications a ON sr.application_id = a.id
        ORDER BY sr.registration_date DESC
    """)
    return render_template('admin/students.html', students=students)

@app.route('/admin/students/delete/<int:reg_id>', methods=['POST'])
@role_required('admin')
def admin_delete_student(reg_id):
    execute_query("DELETE FROM student_registrations WHERE registration_id = %s", (reg_id,))
    flash('Student registration deleted.', 'success')
    return redirect(url_for('admin_students'))


# --- Admin Teachers ---
@app.route('/admin/teachers')
@role_required('admin')
def admin_teachers():
    teachers = execute_query_dict("""
        SELECT t.*, GROUP_CONCAT(DISTINCT CONCAT(ta.grade_level, ' - ', ta.subject_name) SEPARATOR ', ') as assignments
        FROM teachers t
        LEFT JOIN teacher_assignments ta ON t.id = ta.teacher_id
        GROUP BY t.id
        ORDER BY t.created_at DESC
    """)
    return render_template('admin/teachers.html', teachers=teachers)

@app.route('/admin/teachers/add', methods=['GET', 'POST'])
@role_required('admin')
def admin_add_teacher():
    if request.method == 'POST':
        # Generate teacher ID
        count = execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True)
        num = (count[0] if count else 0) + 1
        teacher_id = f"TCH{datetime.now().year}{num:04d}"

        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        gender = request.form.get('gender', 'Male')
        department = request.form.get('department', '').strip()
        dob = request.form.get('date_of_birth', '')
        hire_date = request.form.get('hire_date', '')

        if not first_name or not last_name or not email:
            flash('First name, last name, and email are required.', 'warning')
            return render_template('admin/teacher_form.html', edit=False)

        # Handle file uploads
        profile_pic = ''
        cert_path = ''
        
        if 'profile_picture' in request.files:
            f = request.files['profile_picture']
            if f.filename:
                os.makedirs(os.path.join(UPLOAD_FOLDER, 'teachers'), exist_ok=True)
                fname = f"teacher_{teacher_id}_{f.filename}"
                fpath = os.path.join(UPLOAD_FOLDER, 'teachers', fname)
                f.save(fpath)
                profile_pic = fpath

        if 'certificate' in request.files:
            f = request.files['certificate']
            if f.filename:
                os.makedirs(os.path.join(UPLOAD_FOLDER, 'certificates'), exist_ok=True)
                fname = f"cert_{teacher_id}_{f.filename}"
                fpath = os.path.join(UPLOAD_FOLDER, 'certificates', fname)
                f.save(fpath)
                cert_path = fpath

        # Create user account
        hashed = hash_password('teacher123')
        user_id = execute_query(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, 'teacher')",
            (email, hashed)
        )

        # Insert teacher
        t_id = execute_query("""
            INSERT INTO teachers (user_id, teacher_id, first_name, last_name, date_of_birth,
                gender, email, phone, department, hire_date, certificate_path, profile_picture, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Active')
        """, (user_id, teacher_id, first_name, last_name, dob or None, gender,
              email, phone, department, hire_date or None, cert_path, profile_pic))

        # Handle assignments
        if t_id:
            grades = request.form.getlist('assign_grade[]')
            subjects = request.form.getlist('assign_subject[]')
            for gr, sub in zip(grades, subjects):
                if gr and sub:
                    execute_query("""
                        INSERT INTO teacher_assignments (teacher_id, grade_level, subject_name, academic_year)
                        VALUES (%s, %s, %s, %s)
                    """, (t_id, gr, sub, ACADEMIC_YEAR))

        flash(f'Teacher {first_name} {last_name} added! (ID: {teacher_id})', 'success')
        return redirect(url_for('admin_teachers'))

    return render_template('admin/teacher_form.html', edit=False)

@app.route('/admin/teachers/delete/<int:teacher_pk>', methods=['POST'])
@role_required('admin')
def admin_delete_teacher(teacher_pk):
    teacher = execute_query("SELECT user_id FROM teachers WHERE id = %s", (teacher_pk,), fetch=True, fetch_one=True)
    if teacher and teacher[0]:
        execute_query("DELETE FROM users WHERE id = %s", (teacher[0],))
    execute_query("DELETE FROM teachers WHERE id = %s", (teacher_pk,))
    flash('Teacher deleted.', 'success')
    return redirect(url_for('admin_teachers'))


# --- Admin Courses ---
@app.route('/admin/courses')
@role_required('admin')
def admin_courses():
    grade = request.args.get('grade', 'kg_o')
    table_name = grade_to_subject_table(grade) or 'kg_o'
    
    try:
        subjects = execute_query_dict(f"SELECT * FROM `{table_name}`")
    except:
        subjects = []

    all_grades = [
        'kg_o', 'kg_1', 'kg_2', 'kg_3',
        'grade_1', 'grade_2', 'grade_3', 'grade_4',
        'grade_5', 'grade_6', 'grade_7', 'grade_8',
        'grade_9', 'grade_10',
        'grade_11_natural', 'grade_11_social',
        'grade_12_natural', 'grade_12_social'
    ]
    
    return render_template('admin/courses.html', subjects=subjects,
                           current_grade=grade, all_grades=all_grades)

@app.route('/admin/courses/add', methods=['POST'])
@role_required('admin')
def admin_add_subject():
    grade = request.form.get('grade', 'kg_o')
    subject_name = request.form.get('subject_name', '').strip()
    table_name = grade_to_subject_table(grade) or 'kg_o'
    
    if subject_name:
        try:
            execute_query(f"INSERT INTO `{table_name}` (subject_name, level) VALUES (%s, %s)",
                          (subject_name, grade))
            flash(f'Subject "{subject_name}" added.', 'success')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return redirect(url_for('admin_courses', grade=grade))

@app.route('/admin/courses/delete', methods=['POST'])
@role_required('admin')
def admin_delete_subject():
    grade = request.form.get('grade', 'kg_o')
    subject_id = request.form.get('subject_id')
    table_name = grade_to_subject_table(grade) or 'kg_o'
    
    if subject_id:
        execute_query(f"DELETE FROM `{table_name}` WHERE subject_id = %s", (subject_id,))
        flash('Subject deleted.', 'success')
    return redirect(url_for('admin_courses', grade=grade))


# --- Admin Applications ---
@app.route('/admin/applications')
@role_required('admin')
def admin_applications():
    apps = execute_query_dict("""
        SELECT a.*, u.username
        FROM applications a
        LEFT JOIN users u ON a.user_id = u.id
        ORDER BY a.created_at DESC
    """)
    return render_template('admin/applications.html', applications=apps)

@app.route('/admin/applications/<int:app_id>')
@role_required('admin')
def admin_view_application(app_id):
    app_data = execute_query_dict(
        "SELECT * FROM applications WHERE id = %s", (app_id,), fetch_one=True
    )
    return render_template('admin/application_detail.html', app=app_data)

@app.route('/admin/applications/<int:app_id>/approve', methods=['POST'])
@role_required('admin')
def admin_approve_application(app_id):
    # Using fetch_one=True so app_data is a dict (from execute_query_dict)
    app_data = execute_query_dict(
        "SELECT * FROM applications WHERE id = %s", (app_id,), fetch_one=True
    )
    
    if not app_data:
        flash('Application not found.', 'danger')
        return redirect(url_for('admin_applications'))

    # Update status (both columns for safety)
    execute_query(
        "UPDATE applications SET application_status = 'Approved', status = 'Approved', reviewed_at = NOW() WHERE id = %s", 
        (app_id,)
    )

    # Determine student ID if not set
    student_id = app_data.get('student_id')
    if not student_id:
        count = execute_query("SELECT COUNT(*) FROM student_registrations", fetch=True, fetch_one=True)
        num = (count[0] if count else 0) + 1
        student_id = f"STU{datetime.now().year}{num:04d}"
        execute_query("UPDATE applications SET student_id = %s WHERE id = %s", (student_id, app_id))

    # Create/Update student registration
    # Map selected_grade to grade_level
    grade = app_data.get('selected_grade', app_data.get('grade_level', ''))
    
    execute_query("""
        INSERT INTO student_registrations 
        (student_id, first_name, last_name, gender, grade_level, academic_year, semester, application_id, registration_status)
        VALUES (%s, %s, %s, %s, %s, %s, 'I', %s, 'Registered')
        ON DUPLICATE KEY UPDATE registration_status = 'Registered'
    """, (student_id, app_data.get('first_name', ''), app_data.get('last_name', ''),
          app_data.get('gender', ''), grade,
          ACADEMIC_YEAR, app_id))

    flash(f'Application approved. Student ID: {student_id}', 'success')
    return redirect(url_for('admin_applications'))

@app.route('/admin/applications/<int:app_id>/reject', methods=['POST'])
@role_required('admin')
def admin_reject_application(app_id):
    execute_query("UPDATE applications SET application_status='Rejected', status='Rejected', reviewed_at=NOW() WHERE id=%s", (app_id,))
    flash('Application rejected.', 'info')
    return redirect(url_for('admin_applications'))


# --- Admin Messages ---
@app.route('/admin/messages', methods=['GET', 'POST'])
@role_required('admin')
def admin_messages():
    if request.method == 'POST':
        subject = request.form.get('subject', '').strip()
        body = request.form.get('body', '').strip()
        target_role = request.form.get('target_role', 'All')

        if not subject or not body:
            flash('Subject and message are required.', 'warning')
        else:
            msg_id = execute_query(
                "INSERT INTO messages (sender_id, subject, message_body, message_type) VALUES (%s, %s, %s, 'Announcement')",
                (session['user_id'], subject, body)
            )
            if msg_id:
                if target_role == 'All':
                    recipients = execute_query("SELECT id FROM users WHERE role != 'admin'", fetch=True)
                else:
                    recipients = execute_query("SELECT id FROM users WHERE role = %s", (target_role,), fetch=True)
                for r in (recipients or []):
                    execute_query(
                        "INSERT INTO message_recipients (message_id, recipient_id) VALUES (%s, %s)",
                        (msg_id, r[0])
                    )
                flash(f'Message sent to {len(recipients or [])} users!', 'success')

    # Inbox
    inbox = execute_query_dict("""
        SELECT m.*, u.username as sender_name
        FROM messages m
        JOIN message_recipients mr ON m.id = mr.message_id
        JOIN users u ON m.sender_id = u.id
        WHERE mr.recipient_id = %s
        ORDER BY m.sent_at DESC
    """, (session['user_id'],))

    return render_template('admin/messages.html', inbox=inbox)


# --- Admin Announcements ---
@app.route('/admin/announcements', methods=['GET', 'POST'])
@role_required('admin')
def admin_announcements():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', 'General')
        priority = request.form.get('priority', 'Normal')
        
        if title and content:
            execute_query("""
                INSERT INTO announcements (title, content, category, priority, posted_by)
                VALUES (%s, %s, %s, %s, %s)
            """, (title, content, category, priority, session['user_id']))
            flash('Announcement posted!', 'success')
        else:
            flash('Title and content are required.', 'warning')

    announcements = execute_query_dict(
        "SELECT * FROM announcements ORDER BY created_at DESC"
    )
    return render_template('admin/announcements.html', announcements=announcements)

@app.route('/admin/announcements/delete/<int:ann_id>', methods=['POST'])
@role_required('admin')
def admin_delete_announcement(ann_id):
    execute_query("DELETE FROM announcements WHERE id = %s", (ann_id,))
    flash('Announcement deleted.', 'success')
    return redirect(url_for('admin_announcements'))


# --- Admin Results ---
@app.route('/admin/results')
@role_required('admin')
def admin_results():
    grade = request.args.get('grade', '')
    results = []
    table_name = normalize_grade_to_table(grade) if grade else None
    
    if table_name:
        try:
            results = execute_query_dict(f"""
                SELECT r.*, sr.first_name, sr.last_name
                FROM `{table_name}` r
                LEFT JOIN student_registrations sr ON r.student_id = sr.student_id
                ORDER BY sr.last_name, sr.first_name, r.subject_name
            """)
        except:
            results = []

    all_grades = [
        'KG O', 'KG 1', 'KG 2', 'KG 3',
        'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4',
        'Grade 5', 'Grade 6', 'Grade 7', 'Grade 8',
        'Grade 9', 'Grade 10',
        'Grade 11 Natural', 'Grade 11 Social',
        'Grade 12 Natural', 'Grade 12 Social'
    ]
    return render_template('admin/results.html', results=results,
                           current_grade=grade, all_grades=all_grades,
                           calculate_grade=calculate_grade)

# --- Admin Reports ---
@app.route('/admin/reports')
@role_required('admin')
def admin_reports():
    stats = {}
    stats['total_students'] = (execute_query("SELECT COUNT(*) FROM student_registrations", fetch=True, fetch_one=True) or [0])[0]
    stats['total_teachers'] = (execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True) or [0])[0]
    stats['male_students'] = (execute_query("SELECT COUNT(*) FROM student_registrations WHERE gender='Male'", fetch=True, fetch_one=True) or [0])[0]
    stats['female_students'] = (execute_query("SELECT COUNT(*) FROM student_registrations WHERE gender='Female'", fetch=True, fetch_one=True) or [0])[0]
    
    # Grade distribution
    grade_dist = execute_query(
        "SELECT grade_level, COUNT(*) as cnt FROM student_registrations GROUP BY grade_level ORDER BY grade_level",
        fetch=True
    ) or []
    
    return render_template('admin/reports.html', stats=stats, grade_dist=grade_dist)


# ---------------------------------------------------------------------------
# STUDENT ROUTES
# ---------------------------------------------------------------------------

@app.route('/student')
@role_required('student')
def student_dashboard():
    user_id = session['user_id']
    
    # Get student info
    student = execute_query_dict("""
        SELECT a.*, sr.grade_level, sr.student_id as reg_student_id, sr.registration_status
        FROM applications a
        LEFT JOIN student_registrations sr ON a.student_id = sr.student_id
        WHERE a.user_id = %s
        ORDER BY a.created_at DESC LIMIT 1
    """, (user_id,), fetch_one=True)
    
    announcements = execute_query_dict(
        "SELECT * FROM announcements ORDER BY created_at DESC LIMIT 5"
    )
    
    # Get performance data
    performance = None
    if student and student.get('reg_student_id'):
        sid = student['reg_student_id']
        grade = student.get('grade_level', '')
        table_name = normalize_grade_to_table(grade)
        if table_name:
            try:
                results = execute_query_dict(f"""
                    SELECT subject_name, total FROM `{table_name}`
                    WHERE student_id = %s AND academic_year = %s
                """, (sid, ACADEMIC_YEAR))
                if results:
                    scores = [float(r['total'] or 0) for r in results]
                    performance = {
                        'avg': round(sum(scores) / len(scores), 1) if scores else 0,
                        'subjects': len(results),
                        'grade': calculate_grade(sum(scores) / len(scores) if scores else 0)[0]
                    }
            except:
                pass
    
    return render_template('student/dashboard.html', student=student,
                           announcements=announcements, performance=performance)


# --- Student Application ---
@app.route('/student/application', methods=['GET', 'POST'])
@role_required('student')
def student_application():
    user_id = session['user_id']
    
    if request.method == 'POST':
        # Collect all form data
        # Collect strictly defined form data
        form_data = {
            'first_name': request.form.get('first_name', '').strip(),
            'last_name': request.form.get('last_name', '').strip(),
            'date_of_birth': request.form.get('date_of_birth') or None,
            'gender': request.form.get('gender', 'Male'),
            'nationality': request.form.get('nationality', 'Ethiopian').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'address': request.form.get('address', '').strip(),
            'city': request.form.get('city', '').strip(),
            'state': request.form.get('state', '').strip(),
            'postal_code': request.form.get('postal_code', '').strip(),
            'father_name': request.form.get('father_name', '').strip(),
            'father_occupation': request.form.get('father_occupation', '').strip(),
            'father_phone': request.form.get('father_phone', '').strip(),
            'father_email': request.form.get('father_email', '').strip(),
            'mother_name': request.form.get('mother_name', '').strip(),
            'mother_occupation': request.form.get('mother_occupation', '').strip(),
            'mother_phone': request.form.get('mother_phone', '').strip(),
            'mother_email': request.form.get('mother_email', '').strip(),
            'guardian_name': request.form.get('guardian_name', '').strip(),
            'guardian_relation': request.form.get('guardian_relation', '').strip(),
            'guardian_phone': request.form.get('guardian_phone', '').strip(),
            'guardian_email': request.form.get('guardian_email', '').strip(),
            'selected_grade': request.form.get('selected_grade', '').strip(),
            'previous_school_name': request.form.get('previous_school_name', '').strip(),
            'academic_year': ACADEMIC_YEAR
        }
        
        # File Upload Mapping
        file_fields = {
            'student_photo_path': 'student_photo_path',
            'father_photo_path': 'father_photo_path',
            'mother_photo_path': 'mother_photo_path',
            'student_id_path': 'student_id_path',
            'grade_certificate_path': 'grade_certificate_path'
        }

        import os
        for field_name, db_col in file_fields.items():
            if field_name in request.files:
                file = request.files[field_name]
                if file and file.filename:
                    # Determine folder based on type
                    if 'photo' in field_name:
                        subfolder = 'photos'
                    else:
                        subfolder = 'documents'
                        
                    upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], subfolder)
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'jpg'
                    safe_filename = f"{user_id}_{field_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"
                    file_path = os.path.join(upload_dir, safe_filename)
                    file.save(file_path)
                    
                    # Store relative path for DB
                    form_data[db_col] = os.path.join(subfolder, safe_filename).replace('\\', '/')

        action = request.form.get('action', 'save')
        app_status = 'Submitted' if action == 'submit' else 'Draft'
        form_data['application_status'] = app_status
        
        if app_status == 'Submitted':
            form_data['submitted_at'] = datetime.now()

        # Check existence
        existing = execute_query(
            "SELECT id FROM applications WHERE user_id = %s", (user_id,),
            fetch=True, fetch_one=True
        )

        if existing:
            # UPDATE
            placeholders = ", ".join([f"{k}=%s" for k in form_data.keys()])
            query = f"UPDATE applications SET {placeholders}, updated_at=NOW() WHERE user_id=%s"
            params = list(form_data.values()) + [user_id]
            execute_query(query, tuple(params))
            flash('Application updated successfully.', 'success')
        else:
            # INSERT
            # Generate student_id
            count_res = execute_query("SELECT COUNT(*) FROM applications", fetch=True, fetch_one=True)
            count = (count_res[0] if count_res else 0) + 1
            student_id = f"STU{datetime.now().year}{count:04d}"
            
            form_data['user_id'] = user_id
            form_data['student_id'] = student_id
            form_data['created_at'] = datetime.now()
            
            cols = ", ".join(form_data.keys())
            vals = ", ".join(["%s"] * len(form_data))
            query = f"INSERT INTO applications ({cols}) VALUES ({vals})"
            params = list(form_data.values())
            execute_query(query, tuple(params))
            flash('Application started successfully.', 'success')

        if action == 'submit':
            return redirect(url_for('student_dashboard'))
        return redirect(url_for('student_application'))



    # Load existing
    app_data = execute_query_dict(
        "SELECT * FROM applications WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
        (user_id,), fetch_one=True
    )
    
    all_grades = [
        'KG O', 'KG 1', 'KG 2', 'KG 3',
        'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4',
        'Grade 5', 'Grade 6', 'Grade 7', 'Grade 8',
        'Grade 9', 'Grade 10',
        'Grade 11 Natural', 'Grade 11 Social',
        'Grade 12 Natural', 'Grade 12 Social'
    ]
    
    return render_template('student/application.html', app=app_data, all_grades=all_grades)


# --- Student Results ---
    # --- Student Results ---
@app.route('/student/results')
@role_required('student')
def student_results():
    user_id = session['user_id']
    
    # Get Student ID
    student_app = execute_query(
        "SELECT student_id FROM applications WHERE user_id = %s", 
        (user_id,), fetch=True, fetch_one=True
    )
    
    if not student_app or not student_app[0]:
        flash('No approved application found.', 'warning')
        return render_template('student/results.html', grouped_results=[])
        
    student_id = student_app[0]
    
    # Use ALL possible grades to find results robustly
    all_possible_grades = [
        'KG O', 'KG 1', 'KG 2', 'KG 3',
        'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4',
        'Grade 5', 'Grade 6', 'Grade 7', 'Grade 8',
        'Grade 9', 'Grade 10', 
        'Grade 11 Natural', 'Grade 11 Social',
        'Grade 12 Natural', 'Grade 12 Social'
    ]
    
    grouped = []
    
    for grade in all_possible_grades:
        table_name = normalize_grade_to_table(grade)
        if not table_name: continue
            
        try:
            # Check for ANY results for this student in this table
            # Group by Academic Year and Semester to organize them
            query_meta = f"""
                SELECT DISTINCT academic_year, semester 
                FROM {table_name} 
                WHERE student_id = %s
                ORDER BY academic_year DESC, semester DESC
            """
            meta_rows = execute_query_dict(query_meta, (student_id,))
            
            if meta_rows:
                for meta in meta_rows:
                    ay = meta['academic_year']
                    sem = meta['semester']
                    
                    # Fetch detailed results for this group
                    query_details = f"""
                        SELECT subject_name, mid, assignment, quiz, final, total, result_date
                        FROM {table_name}
                        WHERE student_id = %s AND academic_year = %s AND semester = %s
                    """
                    results = execute_query_dict(query_details, (student_id, ay, sem))
                    
                    if results:
                        for r in results:
                            lg, _ = calculate_grade(r.get('total'))
                            r['letter_grade'] = lg
                            
                        grouped.append({
                            'grade': grade,
                            'year': ay,
                            'semester': sem,
                            'courses': results
                        })
        except Exception:
            pass # Table likely doesn't exist, skip
            
    return render_template('student/results.html', grouped_results=grouped)



# --- Student Courses ---
@app.route('/student/courses')
@role_required('student')
def student_courses():
    user_id = session['user_id']
    
    student = execute_query_dict("""
        SELECT a.student_id, sr.grade_level
        FROM applications a
        LEFT JOIN student_registrations sr ON a.student_id = sr.student_id
        WHERE a.user_id = %s LIMIT 1
    """, (user_id,), fetch_one=True)
    
    subjects = []
    if student and student.get('grade_level'):
        table_name = grade_to_subject_table(student['grade_level'])
        if table_name:
            try:
                subjects = execute_query_dict(f"SELECT * FROM `{table_name}`")
            except:
                subjects = []
    
    return render_template('student/courses.html', student=student, subjects=subjects)


# --- Student Messages ---
@app.route('/student/messages')
@role_required('student')
def student_messages():
    messages = execute_query_dict("""
        SELECT m.*, u.username as sender_name
        FROM messages m
        JOIN message_recipients mr ON m.id = mr.message_id
        JOIN users u ON m.sender_id = u.id
        WHERE mr.recipient_id = %s
        ORDER BY m.sent_at DESC
    """, (session['user_id'],))
    return render_template('student/messages.html', messages=messages)


# --- Student Profile ---
@app.route('/student/profile')
@role_required('student')
def student_profile():
    app_data = execute_query_dict(
        "SELECT * FROM applications WHERE user_id = %s ORDER BY id DESC LIMIT 1",
        (session['user_id'],), fetch_one=True
    )
    reg_data = None
    if app_data and app_data.get('student_id'):
        reg_data = execute_query_dict(
            "SELECT * FROM student_registrations WHERE student_id = %s",
            (app_data['student_id'],), fetch_one=True
        )
    return render_template('student/profile.html', app=app_data, reg=reg_data)


# ---------------------------------------------------------------------------
# TEACHER ROUTES
# ---------------------------------------------------------------------------

@app.route('/teacher')
@role_required('teacher')
def teacher_dashboard():
    user_id = session['user_id']
    
    teacher = execute_query_dict("""
        SELECT * FROM teachers WHERE user_id = %s
    """, (user_id,), fetch_one=True)
    
    assignments = []
    if teacher:
        assignments = execute_query_dict("""
            SELECT * FROM teacher_assignments WHERE teacher_id = %s
        """, (teacher['id'],))
    
    announcements = execute_query_dict(
        "SELECT * FROM announcements ORDER BY created_at DESC LIMIT 5"
    )
    
    return render_template('teacher/dashboard.html', teacher=teacher,
                           assignments=assignments, announcements=announcements)


# --- Teacher Results ---
@app.route('/teacher/results')
@role_required('teacher')
def teacher_results():
    user_id = session['user_id']
    teacher = execute_query_dict("SELECT * FROM teachers WHERE user_id = %s", (user_id,), fetch_one=True)
    
    assignments = []
    students = []
    results = []
    grade = request.args.get('grade', '')
    subject = request.args.get('subject', '')
    
    if teacher:
        assignments = execute_query_dict(
            "SELECT DISTINCT grade_level FROM teacher_assignments WHERE teacher_id = %s",
            (teacher['id'],)
        )
        
        if grade:
            subjects_list = execute_query_dict(
                "SELECT DISTINCT subject_name FROM teacher_assignments WHERE teacher_id = %s AND grade_level = %s",
                (teacher['id'], grade)
            )
        else:
            subjects_list = []
        
        if grade:
            students = execute_query_dict(
                "SELECT * FROM student_registrations WHERE grade_level = %s AND academic_year = %s",
                (grade, ACADEMIC_YEAR)
            )
            
            if subject:
                table_name = normalize_grade_to_table(grade)
                if table_name:
                    try:
                        results = execute_query_dict(f"""
                            SELECT r.*, sr.first_name, sr.last_name
                            FROM `{table_name}` r
                            LEFT JOIN student_registrations sr ON r.student_id = sr.student_id
                            WHERE r.subject_name = %s AND r.academic_year = %s
                            ORDER BY sr.last_name, sr.first_name
                        """, (subject, ACADEMIC_YEAR))
                        for r in results:
                            lg, gp = calculate_grade(r.get('total'))
                            r['letter_grade'] = lg
                    except:
                        results = []
    
    return render_template('teacher/results.html', teacher=teacher,
                           assignments=assignments, students=students,
                           results=results, current_grade=grade,
                           current_subject=subject,
                           subjects_list=subjects_list if grade else [],
                           calculate_grade=calculate_grade)

@app.route('/teacher/results/save', methods=['POST'])
@role_required('teacher')
def teacher_save_result():
    grade = request.form.get('grade', '')
    subject = request.form.get('subject', '')
    student_id = request.form.get('student_id', '')
    semester = request.form.get('semester', 'I')
    mid = request.form.get('mid', 0)
    final = request.form.get('final', 0)
    assignment = request.form.get('assignment', 0)
    quiz = request.form.get('quiz', 0)
    
    table_name = normalize_grade_to_table(grade)
    if not table_name:
        flash('Invalid grade level.', 'danger')
        return redirect(url_for('teacher_results', grade=grade, subject=subject))
    
    try:
        execute_query(f"""
            INSERT INTO `{table_name}` (student_id, semester, academic_year, subject_name, mid, final, assignment, quiz)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE mid=%s, final=%s, assignment=%s, quiz=%s
        """, (student_id, semester, ACADEMIC_YEAR, subject, mid, final, assignment, quiz,
              mid, final, assignment, quiz))
        flash('Result saved successfully!', 'success')
    except Exception as e:
        flash(f'Error saving result: {e}', 'danger')
    
    return redirect(url_for('teacher_results', grade=grade, subject=subject))


# --- Teacher Courses ---
@app.route('/teacher/courses')
@role_required('teacher')
def teacher_courses():
    user_id = session['user_id']
    teacher = execute_query_dict("SELECT * FROM teachers WHERE user_id = %s", (user_id,), fetch_one=True)
    
    assignments = []
    if teacher:
        assignments = execute_query_dict("""
            SELECT ta.*, COUNT(sr.registration_id) as student_count
            FROM teacher_assignments ta
            LEFT JOIN student_registrations sr ON sr.grade_level = ta.grade_level AND sr.academic_year = ta.academic_year
            WHERE ta.teacher_id = %s
            GROUP BY ta.id
        """, (teacher['id'],))
    
    return render_template('teacher/courses.html', teacher=teacher, assignments=assignments)


# --- Teacher Messages ---
@app.route('/teacher/messages')
@role_required('teacher')
def teacher_messages():
    messages = execute_query_dict("""
        SELECT m.*, u.username as sender_name
        FROM messages m
        JOIN message_recipients mr ON m.id = mr.message_id
        JOIN users u ON m.sender_id = u.id
        WHERE mr.recipient_id = %s
        ORDER BY m.sent_at DESC
    """, (session['user_id'],))
    return render_template('teacher/messages.html', messages=messages)


# ---------------------------------------------------------------------------
# FAMILY ROUTES
# ---------------------------------------------------------------------------

@app.route('/family')
@role_required('family')
def family_dashboard():
    user_id = session['user_id']
    
    family = execute_query_dict(
        "SELECT * FROM families WHERE user_id = %s", (user_id,), fetch_one=True
    )
    
    # Find linked students via application parent info
    linked_students = []
    if family:
        linked_students = execute_query_dict("""
            SELECT sr.*, a.first_name as app_first, a.last_name as app_last
            FROM student_registrations sr
            JOIN applications a ON sr.application_id = a.id
            WHERE a.father_phone = %s OR a.mother_phone = %s OR a.guardian_phone = %s
        """, (family.get('father_phone', ''), family.get('mother_phone', ''),
              family.get('guardian_phone', '')))
    
    announcements = execute_query_dict(
        "SELECT * FROM announcements ORDER BY created_at DESC LIMIT 5"
    )
    
    return render_template('family/dashboard.html', family=family,
                           linked_students=linked_students, announcements=announcements)


# --- Family Progress ---
@app.route('/family/progress')
@role_required('family')
def family_progress():
    user_id = session['user_id']
    family = execute_query_dict("SELECT * FROM families WHERE user_id = %s", (user_id,), fetch_one=True)
    
    student_id = request.args.get('student_id', '')
    grade = request.args.get('grade', '')
    results = []
    student_info = None
    
    # Get linked students
    linked_students = []
    if family:
        linked_students = execute_query_dict("""
            SELECT sr.* FROM student_registrations sr
            JOIN applications a ON sr.application_id = a.id
            WHERE a.father_phone = %s OR a.mother_phone = %s OR a.guardian_phone = %s
        """, (family.get('father_phone', ''), family.get('mother_phone', ''),
              family.get('guardian_phone', '')))
    
    if student_id:
        student_info = execute_query_dict(
            "SELECT * FROM student_registrations WHERE student_id = %s", (student_id,), fetch_one=True
        )
        if student_info:
            current_grade = grade or student_info.get('grade_level', '')
            table_name = normalize_grade_to_table(current_grade)
            if table_name:
                try:
                    results = execute_query_dict(f"""
                        SELECT * FROM `{table_name}` WHERE student_id = %s AND academic_year = %s
                        ORDER BY subject_name
                    """, (student_id, ACADEMIC_YEAR))
                    for r in results:
                        lg, gp = calculate_grade(r.get('total'))
                        r['letter_grade'] = lg
                        r['grade_point'] = gp
                except:
                    results = []
    
    return render_template('family/progress.html', family=family,
                           linked_students=linked_students, results=results,
                           student_info=student_info, current_grade=grade)


# --- Family Profile ---
@app.route('/family/profile', methods=['GET', 'POST'])
@role_required('family')
def family_profile():
    user_id = session['user_id']
    
    if request.method == 'POST':
        data = {k: request.form.get(k, '').strip() for k in [
            'father_name', 'father_occupation', 'father_phone', 'father_email',
            'mother_name', 'mother_occupation', 'mother_phone', 'mother_email',
            'guardian_name', 'guardian_relation', 'guardian_phone', 'guardian_email',
            'address', 'city', 'state', 'postal_code', 'emergency_contact'
        ]}
        
        existing = execute_query("SELECT id FROM families WHERE user_id = %s", (user_id,), fetch=True, fetch_one=True)
        
        if existing:
            set_clause = ', '.join(f"{k} = %s" for k in data)
            execute_query(f"UPDATE families SET {set_clause} WHERE user_id = %s",
                          (*data.values(), user_id))
        else:
            # Generate family ID
            count = execute_query("SELECT COUNT(*) FROM families", fetch=True, fetch_one=True)
            num = (count[0] if count else 0) + 1
            family_id = f"FAM{datetime.now().year}{num:04d}"
            
            cols = ', '.join(data.keys())
            placeholders = ', '.join(['%s'] * len(data))
            execute_query(
                f"INSERT INTO families (user_id, family_id, {cols}) VALUES (%s, %s, {placeholders})",
                (user_id, family_id, *data.values())
            )
        
        flash('Profile saved!', 'success')
        return redirect(url_for('family_profile'))
    
    family = execute_query_dict("SELECT * FROM families WHERE user_id = %s", (user_id,), fetch_one=True)
    return render_template('family/profile.html', family=family)


# --- Family Messages ---
@app.route('/family/messages')
@role_required('family')
def family_messages():
    messages = execute_query_dict("""
        SELECT m.*, u.username as sender_name
        FROM messages m
        JOIN message_recipients mr ON m.id = mr.message_id
        JOIN users u ON m.sender_id = u.id
        WHERE mr.recipient_id = %s
        ORDER BY m.sent_at DESC
    """, (session['user_id'],))
    return render_template('family/messages.html', messages=messages)


# ---------------------------------------------------------------------------
# API Endpoints (for AJAX calls)
# ---------------------------------------------------------------------------

@app.route('/api/subjects/<grade>')
@login_required
def api_subjects(grade):
    table_name = grade_to_subject_table(grade)
    if not table_name:
        return jsonify([])
    try:
        subjects = execute_query_dict(f"SELECT * FROM `{table_name}`")
        return jsonify(subjects or [])
    except:
        return jsonify([])

@app.route('/api/students/<grade>')
@login_required
def api_students(grade):
    students = execute_query_dict(
        "SELECT * FROM student_registrations WHERE grade_level = %s AND academic_year = %s",
        (grade, ACADEMIC_YEAR)
    )
    return jsonify(students or [])

@app.route('/api/stats')
@role_required('admin')
def api_stats():
    stats = {
        'total_students': (execute_query("SELECT COUNT(*) FROM student_registrations", fetch=True, fetch_one=True) or [0])[0],
        'total_teachers': (execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True) or [0])[0],
        'pending_apps': (execute_query("SELECT COUNT(*) FROM applications WHERE status='Submitted'", fetch=True, fetch_one=True) or [0])[0],
    }
    return jsonify(stats)


# ---------------------------------------------------------------------------
# Uploaded Files
# ---------------------------------------------------------------------------

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
