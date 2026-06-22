![alt text](image.png)# School Management System

A comprehensive School Management System built with Python and Tkinter, featuring role-based dashboards for Students, Teachers, Families, and Administrators.

## Features

### 🎓 Student Dashboard
- **Application Form**: Three-section form (Student Info, Parent Info, Documents) with agreement/lock mechanism
- **Course Registration**: Browse and register for available courses
- **Results Viewer**: View grades, GPA, and academic performance
- **Messaging**: Send and receive messages from admin/teachers
- **Profile**: View personal information and profile picture

### 👨‍🏫 Teacher Dashboard
- **Result Entry**: Insert and edit student grades for assigned courses
- **Course Management**: View assigned courses and enrolled students
- **Result Publishing**: Publish results for students to view
- **Messaging**: Communicate with admin and students

### 👨‍👩‍👧 Family Dashboard
- **Student Progress**: Monitor linked student(s) academic performance
- **Results Viewing**: Access published grades and GPA
- **Meeting Requests**: Accept/decline meeting invitations
- **Messaging**: Communication with school administration

### 🔧 Admin Dashboard
- **Student Management**: Complete CRUD operations (Add, Edit, Delete, View)
- **Teacher Management**: Manage teachers and assign courses
- **Course Management**: Create and manage course catalog
- **Application Review**: Review and approve/reject student applications
- **Messaging System**: Send bulk messages to specific roles
- **Reports**: Generate Excel/PDF reports for various data

## Installation

### Prerequisites
- Python 3.8+
- WAMPP/XAMPP (MySQL on port 3307)
- Required Python packages

### Setup

1. **Install Python Dependencies**:
```bash
pip install mysql-connector-python pandas reportlab pillow tkcalendar
```

2. **Configure Database**:
   - Start WAMPP/XAMPP
   - Ensure MySQL is running on port 3307
   - Create database named `students`

3. **Initialize Database**:
```bash
# Run the database schema script
mysql -u root -P 3307 < database_schema.sql
```

4. **Configure Settings** (if needed):
   - Edit `config.py` to update database credentials
   - Default: host=localhost, port=3307, user=root, password=''

## Usage

### Running the Application

```bash
python main.py
```

### Default Login Credentials

**Admin Account**:
- Username: `admin`
- Password: `admin1234`

**Creating New Accounts**:
1. Click "Register" on login screen
2. Enter username, password, and select role
3. Login with created credentials

### User Workflows

#### Student Workflow
1. Register/Login → Student Dashboard
2. Complete Application Form (3 sections + documents)
3. Click "I Agree - Submit & Lock" to finalize application
4. Register for courses
5. View published results and GPA
6. Send messages to admin

#### Teacher Workflow
1. Login → Teacher Dashboard
2. Select course from assigned courses
3. Enter/edit student results
4. Publish results for students to view
5. View messages from admin about assignments

#### Family Workflow
1. Login → Family Dashboard
2. Select linked student
3. View academic progress and results
4. Respond to meeting requests
5. Contact administration

#### Admin Workflow
1. Login → Admin Dashboard
2. Add students/teachers with user accounts
3. Assign courses to teachers
4. Review and approve student applications
5. Send announcements to all users or specific roles
6. Generate reports (Excel/PDF)

## Project Structure

```
wampp/
├── main.py                    # Application entry point
├── config.py                  # Configuration settings
├── utils.py                   # Shared utility functions
├── database_schema.sql        # Database schema
│
├── student_dashboard.py       # Student main dashboard
├── student_application.py     # Application form
├── student_courses.py         # Course registration
├── student_results.py         # Results viewer
├── student_messages.py        # Messaging
├── student_profile.py         # Profile viewer
│
├── teacher_dashboard.py       # Teacher main dashboard
├── teacher_results.py         # Result entry/editing
├── teacher_courses.py         # Course viewer
├── teacher_messages.py        # Messaging
│
├── family_dashboard.py        # Family main dashboard
├── family_progress.py         # Student progress viewer
├── family_results.py          # Results viewer
├── family_meetings.py         # Meeting management
│
├── admin_dashboard.py         # Admin main dashboard
├── admin_students.py          # Student CRUD
├── admin_teachers.py          # Teacher CRUD
├── admin_courses.py           # Course management
├── admin_applications.py      # Application review
├── admin_messages.py          # Messaging & announcements
├── admin_reports.py           # Report generation
│
└── uploads/                   # Uploaded files directory
```

## Database Schema

### Main Tables
- `users` - Authentication (username, password, role)
- `students` - Student profiles
- `teachers` - Teacher profiles
- `families` - Family/parent information
- `courses` - Course catalog
- `enrollments` - Student course registrations
- `results` - Student grades
- `applications` - Student application forms
- `application_documents` - Uploaded documents
- `messages` - Internal messaging
- `announcements` - System announcements
- `meetings` - Family-teacher meetings

## Key Features

### Application Lock Mechanism
Once a student clicks "I Agree - Submit & Lock" on their application:
- All form fields become read-only
- Application status changes to "Submitted"
- Cannot be edited by student
- Admin can review and approve/reject

### Role-Based Access Control
- Each user type has a dedicated dashboard
- Automatic routing based on user role after login
- Separate permissions and functionalities

### Grade Calculation
- Weighted scoring: Midterm (30%), Final (50%), Assignment (20%)
- Automatic letter grade and GPA calculation
- Results must be published by teacher before students can view

### File Upload System
- Profile pictures for students and teachers
- Application documents (ID, photo, transcripts, certificates)
- Files stored in `uploads/` directory
- File validation (type and size)

## UI Design

- **Color Scheme**: Blue header (#4a90e2), Light gray background (#f0f2f5)
- **Fonts**: Segoe UI throughout
- **Responsive**: Resizable windows with proper layouts
- **Consistent**: All dashboards follow same design pattern

## Export Functionality

- **Excel Export**: Student lists, teacher lists, course catalogs
- **PDF Export**: Formatted reports with proper pagination
- **Reports**: Enrollment, performance, teacher workload

## Troubleshooting

### Database Connection Issues
- Verify MySQL is running on port 3307
- Check credentials in `config.py`
- Ensure `students` database exists

### Import Errors
```bash
# Install missing packages
pip install mysql-connector-python pandas reportlab pillow tkcalendar
```

### File Upload Issues
- Ensure `uploads/` directory has write permissions
- Check file size limits in `config.py`

## Future Enhancements

- Password hashing (bcrypt)
- Email notifications
- Attendance tracking
- Fee management
- Timetable scheduling
- Online exam system
- Mobile app integration

## License

This project is created for educational purposes.

## Support

For issues or questions, contact the system administrator.

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Author**: School Management System Team
