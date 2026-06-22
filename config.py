"""
Configuration file for School Management System
Contains all database and application settings
"""

# =====================================================
# DATABASE CONFIGURATION
# =====================================================
DB_CONFIG = {
    'host': 'localhost',
    'database': 'school',
    'user': 'root',
    'password': '',
    'port': 3307,
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_general_ci'
}

# =====================================================
# UI STYLING CONSTANTS
# =====================================================
COLORS = {
    'primary': '#1e3a8a',      # Deep Navy Blue
    'secondary': '#64748b',    # Slate Gray
    'accent': '#3b82f6',       # Bright Blue
    'background': '#f8fafc',   # Very light slate background
    'white': '#ffffff',
    'text_dark': '#0f172a',    # Dark Slate
    'text_light': '#475569',   # Medium Slate
    'success': '#10b981',      # Emerald Green
    'danger': '#ef4444',       # Soft Red
    'warning': '#f59e0b',      # Amber
    'info': '#06b6d4',         # Cyan
    'glass_bg': 'rgba(255, 255, 255, 0.8)', # Glass effect background
    'border_light': '#e2e8f0'  # Light gray-blue borders
}

FONTS = {
    'header': ('Outfit', 22, 'bold'),    # Modern geometric sans
    'subheader': ('Outfit', 16, 'bold'),
    'normal': ('Inter', 10),            # Highly readable sans
    'bold': ('Inter', 10, 'bold'),
    'small': ('Inter', 9)
}


# =====================================================
# FILE UPLOAD SETTINGS
# =====================================================
UPLOAD_FOLDER = 'uploads'
ALLOWED_IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp'}
ALLOWED_DOCUMENT_EXTENSIONS = {'.pdf', '.doc', '.docx', '.txt'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# =====================================================
# APPLICATION SETTINGS
# =====================================================
APP_NAME = "School Management System"
APP_VERSION = "1.0.0"
ACADEMIC_YEAR = "2025/2026"
CURRENT_SEMESTER = 1

# =====================================================
# GRADE CALCULATION
# =====================================================
# User's grading scale: A+ for 90+, A for 85+, down to F below 40
GRADE_SCALE = {
    'A+': (90, 100, 4.0),
    'A': (85, 89, 4.0),
    'A-': (80, 84, 3.7),
    'B+': (75, 79, 3.3),
    'B': (70, 74, 3.0),
    'B-': (65, 69, 2.7),
    'C+': (60, 64, 2.3),
    'C': (50, 59, 2.0),
    'C-': (45, 49, 1.7),
    'D': (40, 44, 1.0),
    'F': (0, 39, 0.0)
}

def calculate_grade(score):
    """Calculate letter grade and grade point from numerical score"""
    if score is None:
        return None, None
    
    try:
        score = float(score)
    except:
        return 'F', 0.0
    
    for grade, (min_score, max_score, gp) in GRADE_SCALE.items():
        if min_score <= score <= max_score:
            return grade, gp
    return 'F', 0.0

def score_to_grade(score):
    """Simple function to get just the letter grade from a score"""
    grade, _ = calculate_grade(score)
    return grade or 'F'

# =====================================================
# WINDOW SIZES
# =====================================================
WINDOW_SIZES = {
    'login': '450x400',
    'dashboard': '1200x700',
    'form': '900x600',
    'dialog': '600x400'
}

# =====================================================
# USER ROLES
# =====================================================
ROLES = {
    'ADMIN': 'admin',
    'STUDENT': 'student',
    'TEACHER': 'teacher',
    'FAMILY': 'family'
}

# =====================================================
# MESSAGE TYPES
# =====================================================
MESSAGE_TYPES = ['Personal', 'Announcement', 'System']
MESSAGE_PRIORITIES = ['Low', 'Normal', 'High', 'Urgent']

# =====================================================
# STUDENT STATUS
# =====================================================
STUDENT_STATUS = ['Active', 'Inactive', 'Graduated', 'Suspended']
TEACHER_STATUS = ['Active', 'Inactive', 'On Leave']
APPLICATION_STATUS = ['Draft', 'Submitted', 'Under Review', 'Approved', 'Rejected']
ENROLLMENT_STATUS = ['Enrolled', 'Dropped', 'Completed']
MEETING_STATUS = ['Requested', 'Accepted', 'Declined', 'Completed', 'Cancelled']
