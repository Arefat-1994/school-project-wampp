# QUICK START GUIDE

## Installation (5 minutes)

### Step 1: Install Python Packages
```bash
pip install mysql-connector-python pandas reportlab pillow tkcalendar
```

### Step 2: Start Database
1. Start WAMPP/XAMPP
2. Ensure MySQL is running on port 3307

### Step 3: Create Database
Open MySQL command line or phpMyAdmin:
```sql
CREATE DATABASE students CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
```

### Step 4: Import Schema
```bash
cd c:\Users\User\Desktop\Train\learnp\wampp
mysql -u root -P 3307 students < database_schema.sql
```

### Step 5: Run Application
```bash
python main.py
```

---

## First Login

**Default Admin Account:**
- Username: `admin`
- Password: `admin1234`

---

## Quick Test Workflow

### 1. As Admin (2 minutes)
1. Login as admin
2. Click "Manage Students" → "Add Student"
3. Fill: First Name: John, Last Name: Doe, Email: john@test.com
4. Click "Save Student" (Note the username/password shown)
5. Click "Manage Teachers" → "Add Teacher"
6. Fill: First Name: Jane, Last Name: Smith, Email: jane@test.com, Department: CS
7. Click "Save Teacher"
8. Click "Manage Courses" → "Add Course"
9. Enter: Code: CS101, Name: Intro to CS, Department: CS
10. Logout

### 2. As Student (3 minutes)
1. Login with student credentials from step 1.4
2. Click "Application Form"
3. Fill all required fields (marked with *)
4. Upload a photo and ID
5. Click "Save Draft" (can edit)
6. Click "I Agree - Submit & Lock" (cannot edit anymore)
7. Click "Course Registration"
8. Select CS101 and click "Register for Selected Course"
9. Logout

### 3. As Teacher (2 minutes)
1. Login with teacher credentials from step 1.7
2. Admin needs to assign CS101 to this teacher first:
   - Login as admin
   - Go to "Manage Teachers"
   - Select Jane Smith
   - Click "Assign Course"
   - Enter: CS101
3. Logout admin, login as teacher
4. Click "Insert Results"
5. Select CS101
6. Select John Doe
7. Click "Enter Result for Selected"
8. Enter: Midterm: 85, Final: 90, Assignment: 95
9. Click "Save Result"
10. Click "Publish Results"
11. Logout

### 4. Verify Results (1 minute)
1. Login as John Doe (student)
2. Click "Results / Course Audit"
3. See grades and GPA
4. Logout

---

## Troubleshooting

### "Could not connect to database"
- Check MySQL is running
- Verify port 3307 in WAMPP
- Check config.py has correct credentials

### "Module not found"
```bash
pip install mysql-connector-python pandas reportlab pillow tkcalendar
```

### "Database 'students' does not exist"
```sql
CREATE DATABASE students;
```
Then run database_schema.sql

### Application doesn't start
```bash
# Make sure you're in the right directory
cd c:\Users\User\Desktop\Train\learnp\wampp
python main.py
```

---

## File Structure
```
wampp/
├── main.py              ← START HERE
├── config.py            ← Database settings
├── utils.py             ← Helper functions
├── database_schema.sql  ← Run this first
├── README.md            ← Full documentation
│
├── student_*.py         ← Student modules (6 files)
├── teacher_*.py         ← Teacher modules (4 files)
├── family_*.py          ← Family modules (4 files)
├── admin_*.py           ← Admin modules (8 files)
│
└── uploads/             ← Created automatically
```

---

## Default Passwords

When admin creates accounts:
- Students: `student123`
- Teachers: `teacher123`
- Families: `family123`

Users should change these after first login (feature not yet implemented).

---

## Need Help?

1. Check [README.md](file:///c:/Users/User/Desktop/Train/learnp/wampp/README.md) for full documentation
2. Check [walkthrough.md](file:///C:/Users/User/.gemini/antigravity/brain/c7475ca4-203b-48eb-b1d8-27d1dde0e7dc/walkthrough.md) for detailed features
3. Review database_schema.sql for table structures
4. Check config.py for settings

---

**Total Setup Time: ~10 minutes**  
**Ready to use!** 🎉
