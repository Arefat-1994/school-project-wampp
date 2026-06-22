"""Admin Teachers - Advanced Management with Full Profile Support"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config import COLORS, FONTS, ALLOWED_IMAGE_EXTENSIONS
from utils import execute_query, center_window, export_to_excel, generate_teacher_id, upload_file
import shutil
import os
from tkcalendar import DateEntry
from datetime import datetime

class AdminTeachers:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Manage Teachers - Advanced")
        self.window.geometry("1200x800")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 800)
        
        self.create_ui()
    
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        tk.Label(header, text="Teacher Management System", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Toolbar
        toolbar = tk.Frame(self.window, bg=COLORS['background'])
        toolbar.pack(fill="x", padx=20, pady=10)
        
        tk.Button(toolbar, text="➕ Add New Teacher", bg=COLORS['success'], fg='white', font=FONTS['bold'], 
                 command=self.open_add_teacher_form).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="✏ Edit Selected", bg=COLORS['info'], fg='white', font=FONTS['bold'], 
                 command=self.edit_teacher).pack(side="left", padx=5)
                 
        tk.Button(toolbar, text="🗑 Delete", bg=COLORS['danger'], fg='white', font=FONTS['bold'], 
                 command=self.delete_teacher).pack(side="left", padx=5)
                 
        tk.Button(toolbar, text="🔄 Refresh List", bg=COLORS['secondary'], fg='white', font=FONTS['bold'], 
                 command=self.load_teachers).pack(side="right", padx=5)

        # Main Table
        self.tree_frame = tk.Frame(self.window, bg=COLORS['background'])
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        columns = ("ID", "Teacher ID", "Full Name", "Gender", "Email", "Role", "Grades", "Subjects", "Status")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            w = 150 if col in ["Full Name", "Email", "Subjects"] else 100
            self.tree.column(col, width=w, anchor="center")
            
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.load_teachers()

    def load_teachers(self):
        self.tree.delete(*self.tree.get_children())
        # Join with assignments to show grade/subject (combining multiple if they exist)
        query = """
            SELECT t.id, t.teacher_id, CONCAT(t.first_name, ' ', t.last_name) as full_name, 
                   t.gender, t.email, t.role,
                   GROUP_CONCAT(DISTINCT ta.grade_level SEPARATOR ', ') as grades,
                   GROUP_CONCAT(DISTINCT ta.subject_name SEPARATOR ', ') as subjects,
                   t.status
            FROM teachers t
            LEFT JOIN teacher_assignments ta ON t.id = ta.teacher_id
            GROUP BY t.id
            ORDER BY t.id DESC
        """
        rows = execute_query(query, fetch=True)
        if rows:
            for r in rows:
                self.tree.insert("", "end", values=r)

    def open_add_teacher_form(self):
        self.add_window = tk.Toplevel(self.window)
        self.add_window.title("Add New Teacher Profile")
        self.add_window.geometry("900x700")
        self.add_window.configure(bg=COLORS['background'])
        center_window(self.add_window, 900, 700)
        
        # Scrollable Frame Pattern
        self.add_canvas = tk.Canvas(self.add_window, bg=COLORS['background'])
        scrollbar = ttk.Scrollbar(self.add_window, orient="vertical", command=self.add_canvas.yview)
        scrollable_frame = tk.Frame(self.add_canvas, bg=COLORS['background'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.add_canvas.configure(scrollregion=self.add_canvas.bbox("all"))
        )
        self.add_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.add_canvas.configure(yscrollcommand=scrollbar.set)

        self.add_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Mouse Wheel Support - Safe Hover Binding
        def _bind_mouse(e):
            self.add_canvas.bind_all("<MouseWheel>", self._on_add_scroll)
            self.add_canvas.bind_all("<Button-4>", self._on_add_scroll)
            self.add_canvas.bind_all("<Button-5>", self._on_add_scroll)

        def _unbind_mouse(e):
            self.add_canvas.unbind_all("<MouseWheel>")
            self.add_canvas.unbind_all("<Button-4>")
            self.add_canvas.unbind_all("<Button-5>")

        self.add_canvas.bind("<Enter>", _bind_mouse)
        self.add_canvas.bind("<Leave>", _unbind_mouse)
        
        # Ensure the inner frame takes the canvas width or at least looks good
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas.create_window((0, 0), window=scrollable_frame, anchor="nw"), width=e.width))
        
        # Form Content
        tk.Label(scrollable_frame, text="New Teacher Registration", font=FONTS['header'], 
                bg=COLORS['background'], fg=COLORS['primary']).grid(row=0, column=0, columnspan=2, pady=20)
        
        # Fields Configuration
        fields_frame = tk.Frame(scrollable_frame, bg=COLORS['background'])
        fields_frame.grid(row=1, column=0, columnspan=2, padx=40, pady=10)

        self.entries = {}
        self.photo_path = None
        self.cert_path = None
        self.assignments = [] # List of (grade_cb, subject_cb, frame)

        row = 0
        
        # 1. Names
        tk.Label(fields_frame, text="First Name:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=0, sticky='e', pady=10)
        ent_fn = ttk.Entry(fields_frame, width=30)
        ent_fn.grid(row=row, column=1, sticky='w', padx=10)
        self.entries['first_name'] = ent_fn

        tk.Label(fields_frame, text="Last Name:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=2, sticky='e', pady=10)
        ent_ln = ttk.Entry(fields_frame, width=30)
        ent_ln.grid(row=row, column=3, sticky='w', padx=10)
        self.entries['last_name'] = ent_ln
        row += 1

        # 2. DOB (Year, Month, Day Dropdowns)
        tk.Label(fields_frame, text="Date of Birth:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=0, sticky='e', pady=10)
        dob_frame = tk.Frame(fields_frame, bg=COLORS['background'])
        dob_frame.grid(row=row, column=1, columnspan=3, sticky='w', padx=10)

        years = [str(y) for y in range(datetime.now().year - 65, datetime.now().year - 18)]
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        days = [str(d) for d in range(1, 32)]

        self.dob_year = ttk.Combobox(dob_frame, values=years, width=8, state="readonly")
        self.dob_year.set("Year")
        self.dob_year.pack(side="left", padx=2)
        
        self.dob_month = ttk.Combobox(dob_frame, values=months, width=12, state="readonly")
        self.dob_month.set("Month")
        self.dob_month.pack(side="left", padx=2)
        
        self.dob_day = ttk.Combobox(dob_frame, values=days, width=5, state="readonly")
        self.dob_day.set("Day")
        self.dob_day.pack(side="left", padx=2)
        row += 1

        # 3. Gender & Email
        tk.Label(fields_frame, text="Gender:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=0, sticky='e', pady=10)
        cb_gen = ttk.Combobox(fields_frame, values=["Male", "Female", "Other"], width=28, state="readonly")
        cb_gen.grid(row=row, column=1, sticky='w', padx=10)
        self.entries['gender'] = cb_gen

        tk.Label(fields_frame, text="Email:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=2, sticky='e', pady=10)
        ent_email = ttk.Entry(fields_frame, width=30)
        ent_email.grid(row=row, column=3, sticky='w', padx=10)
        self.entries['email'] = ent_email
        row += 1

        # 4. Phone & Role
        tk.Label(fields_frame, text="Phone:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=0, sticky='e', pady=10)
        ent_phone = ttk.Entry(fields_frame, width=30)
        ent_phone.grid(row=row, column=1, sticky='w', padx=10)
        self.entries['phone'] = ent_phone

        tk.Label(fields_frame, text="Role:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=2, sticky='e', pady=10)
        ent_role = ttk.Entry(fields_frame, width=30)
        ent_role.grid(row=row, column=3, sticky='w', padx=10)
        self.entries['role'] = ent_role
        row += 1

        # 5. Hire Date
        tk.Label(fields_frame, text="Hire Date:", font=FONTS['bold'], bg=COLORS['background']).grid(row=row, column=0, sticky='e', pady=10)
        self.hire_date = DateEntry(fields_frame, width=28, background='darkblue',
                                  foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.hire_date.grid(row=row, column=1, sticky='w', padx=10)
        row += 1

        # 6. File Uploads (Photo & Certificate)
        upload_section = tk.LabelFrame(scrollable_frame, text=" Documents and Media ", font=FONTS['bold'], bg=COLORS['background'], padx=20, pady=10)
        upload_section.grid(row=2, column=0, columnspan=2, sticky='ew', padx=40, pady=20)

        # Profile Picture
        tk.Label(upload_section, text="Profile Picture:", bg=COLORS['background']).grid(row=0, column=0, sticky='e')
        self.btn_photo = tk.Button(upload_section, text="📁 Choose Photo", command=self.browse_photo)
        self.btn_photo.grid(row=0, column=1, padx=10, pady=5)
        self.lbl_photo = tk.Label(upload_section, text="No file", bg=COLORS['background'], fg=COLORS['text_light'])
        self.lbl_photo.grid(row=0, column=2, sticky='w')

        # Certificate
        tk.Label(upload_section, text="Certificate:", bg=COLORS['background']).grid(row=1, column=0, sticky='e')
        self.btn_cert = tk.Button(upload_section, text="📁 Choose Certificate", command=self.browse_cert)
        self.btn_cert.grid(row=1, column=1, padx=10, pady=5)
        self.lbl_cert = tk.Label(upload_section, text="No file", bg=COLORS['background'], fg=COLORS['text_light'])
        self.lbl_cert.grid(row=1, column=2, sticky='w')

        # 7. Multi-Subject Assignment
        assign_section = tk.LabelFrame(scrollable_frame, text=" Grade & Subject Assignments ", font=FONTS['bold'], bg=COLORS['background'], padx=20, pady=10)
        assign_section.grid(row=3, column=0, columnspan=2, sticky='ew', padx=40, pady=20)
        
        self.assign_container = tk.Frame(assign_section, bg=COLORS['background'])
        self.assign_container.pack(fill="x")
        
        tk.Button(assign_section, text="➕ Add Assignment", command=self.add_assignment_row, 
                  bg=COLORS['primary'], fg='white').pack(pady=10)
        
        # Initial assignment row
        self.add_assignment_row()

        # 8. Save Button
        tk.Button(scrollable_frame, text="➕ Add New Teacher (Submit)", command=self.save_teacher, 
                 bg=COLORS['success'], fg='white', font=FONTS['header'], width=35, height=2).grid(row=4, column=0, columnspan=2, pady=40)

    def browse_photo(self):
        filename = filedialog.askopenfilename(title="Select Photo", filetypes=[("Images", "*.png;*.jpg;*.jpeg")])
        if filename:
            self.photo_path = filename
            self.lbl_photo.config(text=os.path.basename(filename), fg=COLORS['success'])

    def browse_cert(self):
        filename = filedialog.askopenfilename(title="Select Certificate", filetypes=[("Documents", "*.pdf;*.doc;*.docx;*.jpg;*.png")])
        if filename:
            self.cert_path = filename
            self.lbl_cert.config(text=os.path.basename(filename), fg=COLORS['success'])

    def add_assignment_row(self):
        row_frame = tk.Frame(self.assign_container, bg=COLORS['background'])
        row_frame.pack(fill="x", pady=5)
        
        tk.Label(row_frame, text="Grade:", bg=COLORS['background']).pack(side="left", padx=5)
        
        grades = [
            "KG O", "KG 1", "KG 2", "KG 3",
            "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", 
            "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10",
            "Grade 11 Natural", "Grade 11 Social", "Grade 12 Natural", "Grade 12 Social"
        ]
        
        grade_cb = ttk.Combobox(row_frame, values=grades, width=15, state="readonly")
        grade_cb.pack(side="left", padx=5)
        
        tk.Label(row_frame, text="Subject:", bg=COLORS['background']).pack(side="left", padx=5)
        subject_cb = ttk.Combobox(row_frame, width=30, state="readonly")
        subject_cb.pack(side="left", padx=5)
        
        # Binding for dynamic subjects
        grade_cb.bind("<<ComboboxSelected>>", lambda e, g=grade_cb, s=subject_cb: self.update_subjects(g, s))
        
        btn_remove = tk.Button(row_frame, text="✖", fg=COLORS['danger'], command=lambda f=row_frame: self.remove_assignment_row(f))
        btn_remove.pack(side="left", padx=10)
        
        self.assignments.append((grade_cb, subject_cb, row_frame))

    def remove_assignment_row(self, frame):
        if len(self.assignments) <= 1:
            messagebox.showwarning("Warning", "At least one assignment is required.")
            return
        frame.destroy()
        self.assignments = [a for a in self.assignments if a[2] != frame]

    def update_subjects(self, grade_cb, subject_cb):
        grade = grade_cb.get()
        if not grade: return
        # Helper: convert a grade label into a safe table name
        def grade_to_table(g: str) -> str:
            parts = g.strip().split()
            if not parts:
                return ""
            p0 = parts[0].upper()
            # KG variants -> kg_<suffix>
            if p0.startswith('KG') or p0 == 'KG':
                # e.g. 'KG 1', 'KG O'
                if len(parts) > 1:
                    suffix = parts[1].lower().replace('.', '').replace('-', '_')
                else:
                    suffix = '1'
                return f"kg_{suffix}"
            # Grade variants -> grade_<rest>
            if p0.lower() == 'grade':
                suffix = '_'.join(p.lower().replace('.', '').replace('-', '_') for p in parts[1:])
                return f"grade_{suffix}"
            # Fallback: sanitize to letters, digits and underscores
            sanitized = ''.join(c.lower() if c.isalnum() else '_' for c in g)
            return sanitized

        table_name = grade_to_table(grade)
        # Validate table_name contains only safe chars
        if not table_name or not all(c.isalnum() or c == '_' for c in table_name):
            subject_cb.config(values=["No subjects found"])
            return

        query = f"SELECT subject_name FROM `{table_name}`"
        try:
            subjects = execute_query(query, fetch=True)
            if subjects:
                subject_list = [s[0] for s in subjects]
                subject_cb.config(values=subject_list)
                subject_cb.set("")
            else:
                subject_cb.config(values=["No subjects found"])
        except Exception:
            subject_cb.config(values=["No subjects found"])

    def save_teacher(self):
        # 1. Validate Core Fields
        data = {k: v.get() for k, v in self.entries.items()}
        required = ["first_name", "last_name", "email", "gender"]
        
        for r in required:
            if not data[r]:
                messagebox.showerror("Error", f"{r.replace('_', ' ').title()} is required!")
                return

        # Validate DOB
        y, m, d = self.dob_year.get(), self.dob_month.get(), self.dob_day.get()
        if y == "Year" or m == "Month" or d == "Day":
            messagebox.showerror("Error", "Please select a complete Date of Birth.")
            return
        
        # Month mapping
        months_map = {"January":"01", "February":"02", "March":"03", "April":"04", "May":"05", "June":"06",
                    "July":"07", "August":"08", "September":"09", "October":"10", "November":"11", "December":"12"}
        dob_str = f"{y}-{months_map[m]}-{int(d):02d}"
        
        # Validate Assignments
        final_assignments = []
        for g_cb, s_cb, _ in self.assignments:
            g, s = g_cb.get(), s_cb.get()
            if not g or not s:
                messagebox.showerror("Error", "Please complete all Grade/Subject assignments.")
                return
            final_assignments.append((g, s))

        # 2. Create User Account
        username = data['email'].split('@')[0]
        password = "teacher123"
        
        try:
            # Check if user exists
            chk = execute_query("SELECT id FROM users WHERE username=%s", (username,), fetch=True)
            if chk:
                messagebox.showerror("Error", "Username/Email already exists.")
                return

            # Check if email exists in teachers table
            chk_email = execute_query("SELECT id FROM teachers WHERE email=%s", (data['email'],), fetch=True)
            if chk_email:
                messagebox.showerror("Error", "A teacher with this email already exists.")
                return

            from utils import hash_password, upload_file
            # 3. Handle File Uploads
            final_photo = upload_file(self.photo_path, "teacher_photos", ALLOWED_IMAGE_EXTENSIONS) if self.photo_path else None
            # Need ALLOWED_DOCUMENT_EXTENSIONS from config or utils
            final_cert = upload_file(self.cert_path, "teacher_certs", {'.pdf', '.doc', '.docx', '.jpg', '.png'}) if self.cert_path else None

            # 4. Save to Database
            user_id = execute_query("INSERT INTO users (username, password, role) VALUES (%s, %s, 'teacher')", 
                                   (username, hash_password(password)))
            
            if not user_id:
                raise Exception("Failed to create user account")

            tid = generate_teacher_id()
            t_query = """
                INSERT INTO teachers 
                (user_id, teacher_id, first_name, last_name, date_of_birth, gender, email, 
                 phone, role, hire_date, certificate_path, profile_picture)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            teacher_pk = execute_query(t_query, (
                user_id, tid, data['first_name'], data['last_name'], dob_str, data['gender'],
                data['email'], data['phone'], data['role'], self.hire_date.get(),
                final_cert, final_photo
            ))
            
            # Save Assignments to teacher_assignments (use the correct table)
            # Add metadata: academic year (current year/next), default semester=1, assigned_at=NOW(), is_active=1
            ay = f"{datetime.now().year}/{datetime.now().year + 1}"
            semester = 1
            for g, s in final_assignments:
                execute_query(
                    "INSERT INTO teacher_assignments (teacher_id, grade_level, subject_name, academic_year, semester, assigned_at, is_active) VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP, %s)",
                    (teacher_pk, g, s, ay, semester, 1)
                )

            messagebox.showinfo("Success", f"Teacher Registered Successfully!\n\n"
                                f"Username: {username}\n"
                                f"Default Password: {password}\n\n"
                                f"Teacher ID: {tid}")
            self.add_window.destroy()
            self.load_teachers()
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not save teacher: {e}")

    def logout(self):
        self.window.destroy()

    def _on_add_scroll(self, event):
        """Handle mouse wheel scrolling in add form"""
        try:
            if not hasattr(self, 'add_canvas') or not self.add_canvas.winfo_exists():
                return
            if event.num == 4:
                self.add_canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                self.add_canvas.yview_scroll(1, "units")
            else:
                self.add_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass

    def edit_teacher(self):
        sel = self.tree.selection()
        if not sel: return
        # Simple edit placeholder
        messagebox.showinfo("Info", "Edit functionality details...")

    def delete_teacher(self):
        sel = self.tree.selection()
        if not sel: return
        if not messagebox.askyesno("Confirm", "Delete this teacher record?"): return
        
        id_val = self.tree.item(sel[0])['values'][0]
        # Safely fetch associated user_id and remove assignments first
        user_row = execute_query("SELECT user_id FROM teachers WHERE id=%s", (id_val,), fetch=True, fetch_one=True)
        user_id = None
        if user_row:
            try:
                user_id = user_row[0]
            except Exception:
                user_id = user_row

        # Delete assignments
        execute_query("DELETE FROM teacher_assignments WHERE teacher_id=%s", (id_val,))

        # Delete teacher record
        execute_query("DELETE FROM teachers WHERE id=%s", (id_val,))

        # Delete user account if linked
        if user_id:
            execute_query("DELETE FROM users WHERE id=%s", (user_id,))

        self.load_teachers()

