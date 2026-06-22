"""
Student Courses - Course Registration
Based on Grade Level
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import execute_query, center_window
import re
from datetime import datetime

class StudentCourses:
    def __init__(self, user_id, student_info):
        self.user_id = user_id
        self.student_info = student_info
        self.application_id = student_info[0]
        self.student_name = f"{student_info[3]} {student_info[4]}"
        self.student_code = student_info[2]
        self.email = student_info[8]
        
        self.grade_level = self.get_student_grade()
        self.selected_semester = tk.StringVar(value="I")
        
        self.window = tk.Toplevel()
        self.window.title("Course Registration")
        self.window.geometry("1100x750")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 750)
        
        self.create_ui()
        
    def get_student_grade(self):
        query = "SELECT selected_grade FROM applications WHERE id = %s"
        result = execute_query(query, (self.application_id,), fetch=True, fetch_one=True)
        if result:
            return result[0]
        return None

    def get_grade_table_name(self, grade):
        if not grade: return None
        raw = str(grade).lower().strip()
        
        if 'kg' in raw:
            if 'o' in raw or '0' in raw: return 'kg_o'
            if '1' in raw: return 'kg_1'
            if '2' in raw: return 'kg_2'
            if '3' in raw: return 'kg_3'
        
        if raw == 'o' or raw == '0': return 'kg_o'
            
        numbers = re.findall(r'\d+', raw)
        if not numbers: return None
        num = int(numbers[0])
        
        if 1 <= num <= 10: return f"grade_{num}"
        if num in [11, 12]:
            stream = "natural"
            if "social" in raw: stream = "social"
            return f"grade_{num}_{stream}"
        return None

    def check_registration_status(self):
        try:
            semester = self.selected_semester.get()
            # 2. Query using string student_id + Year + Semester (Schema matches)
            query = """
                SELECT student_id FROM student_registrations 
                WHERE student_id = %s 
                AND academic_year = %s AND semester = %s
            """
            result = execute_query(query, (self.student_code, ACADEMIC_YEAR, semester), fetch=True, fetch_one=True)
            return result is not None
        except Exception:
            return False

    def is_registration_open(self):
        # NEW LOGIC: Check global status for current academic year and semester
        semester = self.selected_semester.get()
        try:
            query = "SELECT registration_status FROM registration_settings WHERE academic_year = %s AND semester = %s"
            result = execute_query(query, (ACADEMIC_YEAR, semester), fetch=True, fetch_one=True)
            if result:
                return result[0] == 'OPEN'
            
            # If no record, default false
            return False
        except Exception:
            return False

    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=80)
        header.pack(fill="x")
        
        tk.Label(header, text="Course Registration", bg=COLORS['primary'], fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=30, pady=20)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg='white', font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=30, pady=20)
        
        # Main Content Container
        content = tk.Frame(self.window, bg=COLORS['background'])
        content.pack(fill="both", expand=True, padx=40, pady=20)

        # 0. Warning/Status Banner (TOP AREA - Per user request)
        self.top_status_frame = tk.Frame(content, bg=COLORS['background'])
        self.top_status_frame.pack(fill="x", pady=(0, 15))
        self.top_status_label = tk.Label(self.top_status_frame, text="", bg=COLORS['background'], font=("Segoe UI", 12, "bold"))
        self.top_status_label.pack(anchor="w")

        # 1. Student Info
        info_frame = tk.LabelFrame(content, text="Student Information", bg=COLORS['background'], font=FONTS['bold'])
        info_frame.pack(fill='x', pady=(0, 20), ipadx=10, ipady=10)
        
        info_frame.columnconfigure(1, weight=1)
        info_frame.columnconfigure(3, weight=1)
        
        tk.Label(info_frame, text="Full Name:", bg=COLORS['background'], font=FONTS['bold']).grid(row=0, column=0, sticky='e', padx=10, pady=5)
        tk.Label(info_frame, text=self.student_name, bg=COLORS['background'], font=FONTS['normal']).grid(row=0, column=1, sticky='w', padx=10)
        
        tk.Label(info_frame, text="Student ID:", bg=COLORS['background'], font=FONTS['bold']).grid(row=0, column=2, sticky='e', padx=10, pady=5)
        tk.Label(info_frame, text=self.student_code, bg=COLORS['background'], font=FONTS['normal']).grid(row=0, column=3, sticky='w', padx=10)
        
        tk.Label(info_frame, text="Grade Level:", bg=COLORS['background'], font=FONTS['bold']).grid(row=1, column=0, sticky='e', padx=10, pady=5)
        grade_fg = COLORS['success'] if self.grade_level else COLORS['danger']
        tk.Label(info_frame, text=self.grade_level or "Not Assigned", bg=COLORS['background'], fg=grade_fg, font=FONTS['bold']).grid(row=1, column=1, sticky='w', padx=10)
        
        tk.Label(info_frame, text="Email:", bg=COLORS['background'], font=FONTS['bold']).grid(row=1, column=2, sticky='e', padx=10, pady=5)
        tk.Label(info_frame, text=self.email or "N/A", bg=COLORS['background'], font=FONTS['normal']).grid(row=1, column=3, sticky='w', padx=10)

        # 2. Course Table (Middle)
        self.table_container = tk.LabelFrame(content, text=f" Available Courses for {self.grade_level} ", bg=COLORS['background'], font=FONTS['subheader'])
        self.table_container.pack(fill="both", expand=True, pady=(0, 20))
        
        # Semester Filter in Courses area
        filter_row = tk.Frame(self.table_container, bg=COLORS['background'])
        filter_row.pack(fill="x", padx=10, pady=5)
        tk.Label(filter_row, text="Select Registration Semester:", bg=COLORS['background'], font=FONTS['bold']).pack(side="left", padx=5)
        self.semester_cb = ttk.Combobox(filter_row, textvariable=self.selected_semester, values=["I", "II"], state="readonly", width=10)
        self.semester_cb.pack(side="left", padx=5)
        self.semester_cb.bind("<<ComboboxSelected>>", lambda e: self.update_status_ui())
        
        table_frame = tk.Frame(self.table_container, bg='white')
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("#", "Subject Name", "Level")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        self.tree.heading("#", text="#", anchor="center")
        self.tree.heading("Subject Name", text="Subject Name", anchor="w")
        self.tree.heading("Level", text="Level", anchor="center")
        
        self.tree.column("#", width=50, anchor="center")
        self.tree.column("Subject Name", width=500, anchor="w")
        self.tree.column("Level", width=150, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.load_subjects()
        
        # 3. Bottom Action Panel (Success Msg + Buttons)
        # "onthebottom part please add a button that is print option and the message of the revgsiterd successfull"
        self.bottom_frame = tk.Frame(content, bg=COLORS['background'])
        self.bottom_frame.pack(fill="x", side="bottom", pady=10)
        
        # Result Message Label (Bottom)
        self.result_label = tk.Label(self.bottom_frame, text="", bg=COLORS['background'], font=("Segoe UI", 12))
        self.result_label.pack(side="top", pady=(0, 10))
        
        # Action Buttons Container
        self.action_btn_frame = tk.Frame(self.bottom_frame, bg=COLORS['background'])
        self.action_btn_frame.pack(side="top")

        # Buttons
        self.register_btn = tk.Button(self.action_btn_frame, text="REGISTER COURSES", bg=COLORS['success'], fg=COLORS['white'], font=("Segoe UI", 11, "bold"), command=self.register_courses)
        self.print_btn = tk.Button(self.action_btn_frame, text="🖨 Print / PDF Registration Slip", bg=COLORS['primary'], fg='white', font=("Segoe UI", 11, "bold"), command=self.show_registration_slip)
        # Note: Top close button handles closing, but we can keep one here if needed, or remove to avoid clutter as requested "avoid to teh same buttons"
        # "avoid to teh same buttons in the satme area" -> removing redundant close button from bottom if top one exists.
        
        self.update_status_ui()
    
    def update_status_ui(self):
        is_registered = self.check_registration_status()
        is_open = self.is_registration_open()
        
        # Reset UI elements
        self.top_status_label.config(text="") # Clear top warning
        self.result_label.config(text="")     # Clear bottom successmsg
        self.register_btn.pack_forget()
        self.print_btn.pack_forget()
        
        if is_registered:
            # 1. Registered State
            # Warning: none at top (or maybe "Enrolled"?)
            self.top_status_label.config(text=f"Academic Year: {ACADEMIC_YEAR} - Enrolled", fg=COLORS['success'])
            
            # Bottom: Success Message & Print Button
            self.result_label.config(text="✓ Registration Successful!", fg="#16a34a", font=("Segoe UI", 16, "bold"))
            self.table_container.config(text=f" Your Registered Courses for {self.grade_level} ")
            self.print_btn.pack(side="left", padx=10)
            
        elif not is_open:
            # 2. Closed State
            # Warning: Top (Red)
            self.top_status_label.config(text=f"⚠ Registration is currently CLOSED for {ACADEMIC_YEAR}.", fg=COLORS['danger'])
            self.table_container.config(text=f" Course Curriculum for {self.grade_level} ")
            
            # Bottom: Empty (or instructions?)
            self.result_label.config(text="Contact administrator for details.", fg=COLORS['text_dark'], font=("Segoe UI", 10))
            
        else:
            # 3. Open & Not Registered State
            # Warning: Top (Info/Green?)
            self.top_status_label.config(text=f"Registration is OPEN for {ACADEMIC_YEAR}", fg='#28a745')
            
            # Bottom: Instructions & Register Button
            self.result_label.config(text="Please review your subjects above and click Register to enroll.", fg=COLORS['text_dark'], font=("Segoe UI", 11))
            self.table_container.config(text=f" Available Courses for {self.grade_level} ")
            self.register_btn.pack(side="left", padx=10)

    def show_registration_slip(self):
        """Show a printable registration slip"""
        slip = tk.Toplevel(self.window)
        slip.title("Registration Slip (Print Preview)")
        slip.geometry("600x750")
        slip.configure(bg='white')
        center_window(slip, 600, 750)
        
        # Slip Header
        tk.Label(slip, text="OFFICIAL REGISTRATION SLIP", bg='white', font=("Times New Roman", 18, "bold", "underline")).pack(pady=(30, 10))
        tk.Label(slip, text=f"Academic Year: {ACADEMIC_YEAR}", bg='white', font=("Times New Roman", 14)).pack()
        tk.Label(slip, text=f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", bg='white', font=("Times New Roman", 10)).pack(pady=(0, 20))
        
        # Student Details
        details_frame = tk.Frame(slip, bg='white', bd=2, relief='groove', padx=20, pady=15)
        details_frame.pack(fill='x', padx=40)
        
        tk.Label(details_frame, text=f"Student Name: {self.student_name}", bg='white', font=("Arial", 11, 'bold'), anchor='w').pack(fill='x')
        tk.Label(details_frame, text=f"Student ID: {self.student_code}", bg='white', font=("Arial", 11), anchor='w').pack(fill='x')
        tk.Label(details_frame, text=f"Grade Level: {self.grade_level}", bg='white', font=("Arial", 11), anchor='w').pack(fill='x')
        
        # Course List
        tk.Label(slip, text="Registered Courses", bg='white', font=("Arial", 12, "bold")).pack(pady=(30, 10), fill='x', padx=40)
        
        tree_frame = tk.Frame(slip, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=40, pady=(0, 20))
        
        slip_tree = ttk.Treeview(tree_frame, columns=("#", "Subject", "Level"), show="headings", height=10)
        slip_tree.heading("#", text="#", anchor='center')
        slip_tree.heading("Subject", text="Subject Name", anchor='w')
        slip_tree.heading("Level", text="Level", anchor='center')
        slip_tree.column("#", width=50, anchor='center')
        slip_tree.column("Subject", width=350, anchor='w')
        slip_tree.column("Level", width=100, anchor='center')
        slip_tree.pack(fill='both', expand=True)
        
        # Copy items from main tree
        for item in self.tree.get_children():
            vals = self.tree.item(item)['values']
            if vals:
                # vals[0] is #, vals[1] is Subject Name, vals[2] is Level
                # We show Subject and potentially Level in the slip list
                slip_tree.insert("", "end", values=(vals[0], vals[1], vals[2]))
                
        # Footer
        tk.Label(slip, text="This is a computer-generated document.", bg='white', fg='gray', font=("Arial", 9, "italic")).pack(side='bottom', pady=20)
        
        # Print Button 
        btn_frame = tk.Frame(slip, bg='white')
        btn_frame.pack(side='bottom', pady=20)
        
        def print_action():
            from tkinter import filedialog
            from utils import generate_registration_pdf
            
            # Prepare student data for the PDF
            # We construct a dictionary matching what generate_registration_pdf expects
            student_data = {
                'student_id': self.student_code,
                'first_name': self.student_name.split()[0],
                'last_name': " ".join(self.student_name.split()[1:]),
                'grade': self.grade_level,
                'email': self.email,
                # Add other fields if available in self.student_info, handling indices carefully
                # applications table: id, user_id, student_id, first_name, last_name, dob, gender, ...
                'dob': self.student_info[5] if len(self.student_info) > 5 else "N/A",
                'gender': self.student_info[6] if len(self.student_info) > 6 else "N/A",
                'address': self.student_info[10] if len(self.student_info) > 10 else "N/A", 
                'phone': self.student_info[9] if len(self.student_info) > 9 else "N/A",
                'father_name': self.student_info[18] if len(self.student_info) > 18 else "N/A", # Assuming standard index
                # We can also fetch registered courses to add to the PDF
                'courses': []
            }
            
            # Get courses from tree
            courses = []
            for item in self.tree.get_children():
                vals = self.tree.item(item)['values']
                if vals:
                    # vals[0] is #, vals[1] is Subject Name, vals[2] is Level
                    courses.append((vals[1], vals[2])) 
            student_data['courses'] = courses

            # Ask user where to save
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Registration_Slip_{self.student_code}.pdf",
                title="Save Registration Slip"
            )
            
            if filename:
                if generate_registration_pdf(student_data, filename):
                    messagebox.showinfo("Success", f"Registration Slip saved to:\n{filename}")
                    slip.destroy()
            
        tk.Button(btn_frame, text="🖨 Download PDF Slip", command=print_action, bg=COLORS['primary'], fg='white', width=20).pack(side='left', padx=10)
        tk.Button(btn_frame, text="Close", command=slip.destroy, bg=COLORS['danger'], fg='white', width=15).pack(side='left', padx=10)


    def load_subjects(self):
        table_name = self.get_grade_table_name(self.grade_level)
        for item in self.tree.get_children(): self.tree.delete(item)
        if not table_name:
            self.tree.insert("", "end", values=(f"ERROR: Invalid Grade", "-"))
            return
        try:
            subjects = execute_query(f"SELECT subject_name, level FROM {table_name}", fetch=True)
            if subjects:
                for i, sub in enumerate(subjects, 1):
                    self.tree.insert("", "end", values=(i, sub[0], sub[1]))
            else:
                self.tree.insert("", "end", values=("-", "No subjects found", "-"))
        except Exception as e:
            self.tree.insert("", "end", values=("-", "Error loading subjects", "-"))
            print(e)
            # Try creating table on fly if missing? No, relying on setup_tables now.

    def register_courses(self):
        if messagebox.askyesno("Confirm Registration", "Register?"):
            try:
                # Insert into the dedicated table using user's EXACT schema (no id)
                parts = self.student_name.strip().split()
                first = parts[0]
                last = parts[-1] if len(parts) > 1 else ""
                
                # Fetch gender correctly from DB to avoid index errors
                # (student_info indices can be unreliable for specific columns)
                try:
                    g_res = execute_query("SELECT gender FROM applications WHERE id=%s", (self.application_id,), fetch=True, fetch_one=True)
                    gender = g_res[0] if g_res else 'Male' # Default fallback if missing, but should exist
                except Exception:
                    gender = self.student_info[6] if len(self.student_info) > 6 else 'Male'
                
                semester = self.selected_semester.get()
                query = """
                    INSERT INTO student_registrations 
                    (application_id, student_id, first_name, last_name, gender, grade_level, academic_year, semester, registration_status) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Enrolled')
                """
                # Use self.student_code (STU...) for student_id column
                execute_query(query, (self.application_id, self.student_code, first, last, gender, self.grade_level, ACADEMIC_YEAR, semester))
                
                # Removed 'is_registered' update as per user request to use ONLY existing table values
                # and to avoid "Unknown column 'is_registered'" error.

                self.update_status_ui()
                messagebox.showinfo("Success", "Registered Successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
