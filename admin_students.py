"""Admin Students - Complete CRUD for Students"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from config import COLORS, FONTS
from utils import execute_query, center_window, export_to_excel, export_to_pdf, generate_student_id

class AdminStudents:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Manage Students")
        self.window.geometry("1100x700")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 700)
        
        self.create_ui()
    
    def create_ui(self):
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Student Management", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        # Search
        search_frame = tk.Frame(self.window, bg=COLORS['background'])
        search_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(search_frame, text="🔍 Search:", bg=COLORS['background'], font=FONTS['bold']).pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.load_students())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=5)
        
        # Grade Filter
        tk.Label(search_frame, text="🎓 Grade Level:", bg=COLORS['background'], font=FONTS['bold']).pack(side="left", padx=(20, 5))
        self.grade_filter = tk.StringVar(value="All")
        grade_levels = [
            "All", "KG O", "KG 1", "KG 2", "KG 3",
            "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", 
            "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10",
            "Grade 11 Natural", "Grade 11 Social", "Grade 12 Natural", "Grade 12 Social"
        ]
        self.grade_cb = ttk.Combobox(search_frame, textvariable=self.grade_filter, values=grade_levels, state="readonly", width=15)
        self.grade_cb.pack(side="left", padx=5)
        self.grade_cb.bind("<<ComboboxSelected>>", lambda e: self.load_students())
        
        # Table
        columns = ("ID", "Student ID", "Name", "Grade", "Email", "Phone", "Year", "Semester", "Status")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 180 if col == "Name" else (140 if col == "Email" else 80)
            if col == "Grade": width = 120
            self.tree.column(col, width=width, anchor="center")
        
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 20))
        
        # Mouse Wheel Support
        self.tree.bind("<MouseWheel>", lambda e: self.tree.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.tree.bind("<Button-4>", lambda e: self.tree.yview_scroll(-1, "units"))
        self.tree.bind("<Button-5>", lambda e: self.tree.yview_scroll(1, "units"))
        
        # No Results Label
        self.no_results_lbl = tk.Label(self.window, text="❌ No registered students found matching your criteria.", 
                                      bg=COLORS['background'], fg=COLORS['danger'], font=FONTS['bold'])
        
        # Buttons
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(btn_frame, text="Add Student", bg=COLORS['success'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.add_student).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Add from Application", bg=COLORS['primary'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.add_from_application).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Edit", bg=COLORS['info'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.edit_student).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.delete_student).pack(side="left", padx=5)
        tk.Button(btn_frame, text="View Details", bg=COLORS['primary'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.view_details).pack(side="left", padx=5)
        tk.Button(btn_frame, text="View Applications", bg=COLORS['secondary'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.view_applications).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Course Audit", bg="#673AB7", fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.course_audit).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Export Excel", bg=COLORS['warning'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.export_excel).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Export PDF", bg=COLORS['warning'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.export_pdf).pack(side="left", padx=5)
        
        self.load_students()
    
    def load_students(self):
        self.tree.delete(*self.tree.get_children())
        
        search = self.search_var.get().lower()
        grade_sel = self.grade_filter.get()
        
        # Primary source is now student_registrations to ensure all registered students show up
        query = """
            SELECT DISTINCT sr.registration_id, sr.student_id, CONCAT(sr.first_name, ' ', sr.last_name), 
                   sr.grade_level, COALESCE(s.email, 'Pending'), COALESCE(s.phone, 'Pending'), 
                   sr.academic_year, sr.semester, sr.registration_status
            FROM student_registrations sr
            LEFT JOIN students s ON sr.student_id = s.student_id
            WHERE sr.registration_status IN ('Registered', 'Enrolled')
            AND (LOWER(CONCAT(sr.first_name, ' ', sr.last_name)) LIKE %s 
                 OR LOWER(sr.student_id) LIKE %s)
        """
        params = [f"%{search}%", f"%{search}%"]
        
        if grade_sel != "All":
            query += " AND sr.grade_level = %s"
            params.append(grade_sel)
            
        query += " ORDER BY sr.student_id"
        
        students = execute_query(query, tuple(params), fetch=True)
        
        if students:
            self.no_results_lbl.pack_forget()
            for student in students:
                self.tree.insert("", "end", values=student)
        else:
            self.no_results_lbl.pack(pady=20)
    
    def add_student(self):
        """Redirect to official application form for adding new students"""
        from student_application import StudentApplication
        StudentApplication(self.user_id, None)
    
    def edit_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student.")
            return
        
        # Use student_id (VARCHAR) from values[1]
        student_code = self.tree.item(selected[0])['values'][1]
        
        # Simple edit dialog
        new_email = simpledialog.askstring("Edit Email", "New Email:")
        new_phone = simpledialog.askstring("Edit Phone", "New Phone:")
        
        if new_email or new_phone:
            query = "UPDATE students SET email=COALESCE(%s, email), phone=COALESCE(%s, phone) WHERE student_id=%s"
            execute_query(query, (new_email, new_phone, student_code))
            messagebox.showinfo("Success", "Student updated!")
            self.load_students()
    
    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student.")
            return
        
        # Get student_id (VARCHAR) from values[1] for reliable deletion across tables
        student_code = self.tree.item(selected[0])['values'][1]
        
        if not messagebox.askyesno("Confirm", f"Delete student {student_code}? This will remove registration, profile, and user account."):
            return
        
        try:
            # 1. Get user_id from students table before deleting it
            user_res = execute_query("SELECT user_id FROM students WHERE student_id=%s", (student_code,), fetch=True, fetch_one=True)
            user_id = user_res[0] if user_res else None
            
            # 2. Delete from student_registrations
            execute_query("DELETE FROM student_registrations WHERE student_id=%s", (student_code,))
            
            # 3. Delete from students
            execute_query("DELETE FROM students WHERE student_id=%s", (student_code,))
            
            # 4. Delete from users if found
            if user_id:
                execute_query("DELETE FROM users WHERE id=%s", (user_id,))
            
            messagebox.showinfo("Success", "Student and all associated records deleted!")
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete student: {e}")
    
    def view_details(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student.")
            return
        
        student_code = self.tree.item(selected[0])['values'][1]
        query = """
            SELECT sr.student_id, sr.first_name, sr.last_name, sr.gender, 
                   sr.grade_level, sr.academic_year, sr.semester, sr.registration_status,
                   COALESCE(s.email, 'N/A'), COALESCE(s.phone, 'N/A'), COALESCE(s.address, 'N/A')
            FROM student_registrations sr
            LEFT JOIN students s ON sr.student_id = s.student_id
            WHERE sr.student_id = %s
        """
        student = execute_query(query, (student_code,), fetch=True, fetch_one=True)
        
        if student:
            details = f"""
Student ID: {student[0]}
Name: {student[1]} {student[2]}
Grade Level: {student[4]}
Email: {student[8]}
Phone: {student[9]}
Gender: {student[3]}
Address: {student[10]}
Registration Status: {student[7]}
Academic Year: {student[5]}, Semester: {student[6]}
            """
            messagebox.showinfo("Student Details", details)
    
    def export_excel(self):
        query = "SELECT * FROM students"
        data = execute_query(query, fetch=True)
        columns = ["ID", "User ID", "Student ID", "First Name", "Last Name", "DOB", "Gender", 
                  "Email", "Phone", "Address", "City", "State", "Postal", "Profile", "Admission", 
                  "Year", "Semester", "Status"]
        export_to_excel(data, columns, "students_export.xlsx")
    
    def export_pdf(self):
        query = "SELECT student_id, CONCAT(first_name, ' ', last_name), email, phone, status FROM students"
        data = execute_query(query, fetch=True)
        columns = ["Student ID", "Name", "Email", "Phone", "Status"]
        export_to_pdf(data, columns, "Student List", "students_export.pdf")
    
    def view_applications(self):
        """View all submitted applications"""
        dialog = tk.Toplevel(self.window)
        dialog.title("View Applications")
        dialog.geometry("1200x600")
        dialog.configure(bg=COLORS['background'])
        center_window(dialog, 1200, 600)
        
        # Header
        header = tk.Frame(dialog, bg=COLORS['primary'], height=50)
        header.pack(fill="x")
        tk.Label(header, text="Student Applications", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=10)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'],
                 command=dialog.destroy).pack(side="right", padx=20)
        
        # Search
        search_frame = tk.Frame(dialog, bg=COLORS['background'])
        search_frame.pack(fill="x", padx=20, pady=10)
        tk.Label(search_frame, text="Search:", bg=COLORS['background']).pack(side="left")
        search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=search_var, width=40).pack(side="left", padx=10)
        
        # Filter by status
        tk.Label(search_frame, text="Status:", bg=COLORS['background']).pack(side="left", padx=(20, 5))
        status_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(search_frame, textvariable=status_var, 
                                   values=["All", "Pending", "Submitted", "Approved", "Rejected"],
                                   state="readonly", width=15)
        status_combo.pack(side="left")
        
        # Applications table
        columns = ("ID", "Student ID", "Name", "Email", "Phone", "Gender", "Grade", "Status", "Submitted")
        tree = ttk.Treeview(dialog, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            width = 150 if col in ("Name", "Email") else 100
            tree.column(col, width=width, anchor="center")
        
        scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
        scrollbar.pack(side="left", fill="y", pady=10)
        
        def load_applications():
            tree.delete(*tree.get_children())
            search = search_var.get().lower()
            status_filter = status_var.get()
            
            query = """
                SELECT id, student_id, CONCAT(first_name, ' ', last_name), email, phone, 
                       gender, selected_grade, application_status, submitted_at
                FROM applications
                WHERE LOWER(CONCAT(COALESCE(first_name, ''), ' ', COALESCE(last_name, ''), ' ', COALESCE(student_id, ''))) LIKE %s
            """
            params = [f"%{search}%"]
            
            if status_filter != "All":
                query += " AND application_status = %s"
                params.append(status_filter)
            
            query += " ORDER BY submitted_at DESC"
            
            apps = execute_query(query, tuple(params), fetch=True)
            if apps:
                for app in apps:
                    tree.insert("", "end", values=app)
        
        search_var.trace("w", lambda *args: load_applications())
        status_combo.bind("<<ComboboxSelected>>", lambda e: load_applications())
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        def view_full_application():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an application.")
                return
            app_id = tree.item(selected[0])['values'][0]
            # Open the student application form in view mode by application id
            from student_application import StudentApplication
            StudentApplication(self.user_id, None, app_id)
        
        def approve_application():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an application.")
                return
            app_id = tree.item(selected[0])['values'][0]
            
            if messagebox.askyesno("Approve", "Approve this application and create student account?"):
                # Get application data
                app_query = "SELECT * FROM applications WHERE id = %s"
                app_data = execute_query(app_query, (app_id,), fetch=True, fetch_one=True)
                
                if app_data:
                    # Create user and student from application data
                    # Map column indices to values based on your table structure
                    student_id = app_data[2]  # student_id
                    first_name = app_data[3]  # first_name
                    last_name = app_data[4]  # last_name
                    dob = app_data[5]  # date_of_birth
                    gender = app_data[6]  # gender
                    email = app_data[8]  # email
                    phone = app_data[9]  # phone
                    address = app_data[10]  # address
                    city = app_data[11]  # city
                    state = app_data[12]  # state
                    postal = app_data[13]  # postal_code
                    
                    # Create user account using utility function (which handles hashing)
                    from utils import create_user
                    username = email # Use application email as username
                    user_id = create_user(username, "student123", "student")
                    
                    if user_id:
                        # Create student record
                        student_query = """
                            INSERT INTO students (user_id, student_id, first_name, last_name, 
                                                 date_of_birth, gender, email, phone, address, 
                                                 city, state, postal_code, admission_date)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURDATE())
                        """
                        execute_query(student_query, (user_id, student_id, first_name, last_name,
                                                     dob, gender, email, phone, address,
                                                     city, state, postal))
                        
                        # also insert into student_registrations
                        grade_level = app_data[28] if len(app_data) > 28 else "Grade 1"
                        from config import ACADEMIC_YEAR
                        reg_query = """
                            INSERT INTO student_registrations (student_id, first_name, last_name, 
                                                             gender, grade_level, academic_year, 
                                                             application_id, registration_status, registration_date)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, 'Registered', CURRENT_TIMESTAMP)
                        """
                        execute_query(reg_query, (student_id, first_name, last_name, gender, grade_level, ACADEMIC_YEAR, app_id))

                        # Update application status
                        execute_query("""
                            UPDATE applications SET application_status='Approved', 
                                   reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP
                            WHERE id=%s
                        """, (self.user_id, app_id))
                        
                        messagebox.showinfo("Success", f"Application approved!\n\nUsername: {username}\nPassword: student123")
                        load_applications()
                        self.load_students()
        
        def reject_application():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an application.")
                return
            app_id = tree.item(selected[0])['values'][0]
            
            notes = simpledialog.askstring("Rejection Notes", "Enter rejection reason:")
            if notes:
                execute_query("""
                    UPDATE applications SET application_status='Rejected', 
                           reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP, review_notes=%s
                    WHERE id=%s
                """, (self.user_id, notes, app_id))
                messagebox.showinfo("Rejected", "Application has been rejected.")
                load_applications()
        
        tk.Button(btn_frame, text="View Full Application", bg=COLORS['info'], fg=COLORS['white'],
                 font=FONTS['bold'], command=view_full_application).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Approve & Create Student", bg=COLORS['success'], fg=COLORS['white'],
                 font=FONTS['bold'], command=approve_application).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Reject", bg=COLORS['danger'], fg=COLORS['white'],
                 font=FONTS['bold'], command=reject_application).pack(side="left", padx=5)
        
        load_applications()
    
    def course_audit(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to audit.")
            return
        
        # Use student_id (VARCHAR) values[1] for reliable cross-table lookup
        student_code = self.tree.item(selected[0])['values'][1]
        
        from family_progress import StudentAudit
        StudentAudit(self.user_id, student_lookup=student_code)

    def add_from_application(self):
        """Open a new application form for admin to add a student"""
        from student_application import StudentApplication
        StudentApplication(self.user_id, None)
