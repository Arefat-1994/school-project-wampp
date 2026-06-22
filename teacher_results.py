"""
Teacher Results - Insert and View/Edit Student Results
Based on Grade Level Tables (e.g. result_kg_o)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import execute_query, center_window, calculate_grade, get_user_by_id, normalize_grade_to_table

class TeacherResults:
    def __init__(self, user_id, teacher_id, mode='insert'):
        self.user_id = user_id
        self.teacher_id = teacher_id
        self.mode = mode
        
        # Fetch current user details for "Submitted By"
        self.current_user_name = "Unknown"
        if self.user_id:
            u = get_user_by_id(self.user_id)
            if u:
                # u: id, username, password, role...
                self.current_user_name = f"{u[1]} ({u[3]})" # username (role)
        
        self.selected_grade = tk.StringVar()
        self.window = tk.Toplevel()
        self.window.title("Manage Student Results")
        self.window.geometry("1100x700")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 700)
        self.window.focus_force()
        self.create_ui()

    # ... (skipping to save method in open_result_popup) ...
    


    
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="Student Results Management", bg=COLORS['primary'], fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Filter Frame (Top)
        filter_frame = tk.LabelFrame(self.window, text="Select Class", bg=COLORS['background'], font=FONTS['bold'])
        filter_frame.pack(fill="x", padx=20, pady=10)
        
        # Grade Selection
        tk.Label(filter_frame, text="Grade Level:", bg=COLORS['background']).pack(side="left", padx=10, pady=10)
        # assigned_grades
        assigned_grades = self.get_assigned_grades()
        if not assigned_grades:
            assigned_grades = [] # No assignments found
            
        self.grade_cb = ttk.Combobox(filter_frame, textvariable=self.selected_grade, values=assigned_grades, state="readonly", width=20)
        self.grade_cb.pack(side="left", padx=10)
        self.grade_cb.bind("<<ComboboxSelected>>", self.load_students)
        
        tk.Button(filter_frame, text="🔄 Load Students", command=self.load_students, bg=COLORS['info'], fg='white').pack(side="left", padx=20)

        # Main Table Area
        self.tree_frame = tk.Frame(self.window, bg=COLORS['background'])
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Updated Columns: Basic Info as requested
        columns = ("Student ID", "First Name", "Last Name", "Gender", "Grade", "Year", "Semester")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            w = 150 if "Name" in col else 100
            self.tree.column(col, width=w, anchor="center")
            
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bottom Buttons
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(btn_frame, text="✏️ Edit Student Result", command=self.open_result_popup, bg="#f59e0b", fg='white', font=FONTS['bold'], width=22).pack(side="left", padx=5)
        tk.Button(btn_frame, text="➕ Insert New Result", command=self.open_result_popup, bg=COLORS['success'], fg='white', font=FONTS['bold'], width=22).pack(side="left", padx=5)
        tk.Button(btn_frame, text="📄 View Full Report", command=self.open_student_report, bg=COLORS['info'], fg='white', font=FONTS['bold'], width=20).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Close", command=self.window.destroy, bg=COLORS['danger'], fg='white', font=FONTS['bold'], width=10).pack(side="right", padx=5)

    def get_assigned_grades(self):
        """Fetch grades assigned to this teacher"""
        try:
            q = "SELECT DISTINCT grade_level FROM teacher_assignments WHERE teacher_id=%s AND is_active=1"
            res = execute_query(q, (self.teacher_id,), fetch=True)
            if res:
                return sorted([r[0] for r in res])
        except Exception as e:
            print(f"Error fetching assignments: {e}")
        return []

    def get_assigned_subjects(self, grade):
        """Fetch subjects assigned to this teacher for a specific grade"""
        try:
            q = "SELECT DISTINCT subject_name FROM teacher_assignments WHERE teacher_id=%s AND grade_level=%s AND is_active=1"
            res = execute_query(q, (self.teacher_id, grade), fetch=True)
            if res:
                return sorted([r[0] for r in res])
        except Exception as e:
            print(f"Error fetching subjects: {e}")
        return []

    def get_table_name(self, grade):
        """Standardized table name mapping"""
        return normalize_grade_to_table(grade)

    def open_student_report(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Please select a student to view their full report.")
            return

        item = self.tree.item(selected[0])
        student_id = item['values'][0]
        # Calculate full name safely
        try:
             first = item['values'][1]
             last = item['values'][2]
             student_name = f"{first} {last}"
        except:
             student_name = "Student"

        grade = self.selected_grade.get()
        # Indexes might vary based on treeview columns from previous steps
        # Columns: "Student ID", "First Name", "Last Name", "Gender", "Grade", "Year", "Semester"
        # 0=ID, 1=First, 2=Last, 3=Gender, 4=Grade, 5=Year, 6=Sem
        if len(item['values']) > 6:
            student_year = item['values'][5] # Academic Year from list
            student_sem = item['values'][6] # Semester from list
        else:
            student_year = ACADEMIC_YEAR
            student_sem = "I"
        
        # Determine table
        res_table = self.get_table_name(grade)
        
        # Create Report Window
        rep = tk.Toplevel(self.window)
        rep.title(f"Student Report Card: {student_name}")
        rep.geometry("900x600")
        center_window(rep, 900, 600)
        rep.configure(bg='white')
        
        # Header
        tk.Label(rep, text=f"Student Report Card", font=FONTS['header'], bg='white', fg=COLORS['primary']).pack(pady=(20,5))
        tk.Label(rep, text=f"Student: {student_name} | ID: {student_id}", font=FONTS['subheader'], bg='white').pack(pady=5)
        tk.Label(rep, text=f"Grade: {grade} | Year: {student_year} | Sem: {student_sem}", font=FONTS['normal'], bg='white').pack(pady=5)
        
        # Table
        tree_frame = tk.Frame(rep, bg='white')
        tree_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        cols = ("Subject", "Mid (20%)", "Final (50%)", "Assign (15%)", "Quiz (15%)", "Total (100%)", "Grade")
        tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=15)
        
        for col in cols:
            tree.heading(col, text=col)
            w = 100
            if col == "Subject": w = 200
            tree.column(col, width=w, anchor="center" if col != "Subject" else "w")
            
        tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        
        # Fetch Data
        try:
            # Map semester for results table if stored as I/II
            db_sem = student_sem
            if student_sem == '1': db_sem = 'I'
            if student_sem == '2': db_sem = 'II'
            
            # Query strictly
            q = f"""
                SELECT subject_name, mid, final, assignment, quiz, total 
                FROM {res_table}
                WHERE student_id = %s AND (academic_year = %s OR academic_year IS NULL) AND semester = %s
            """
            
            rows = execute_query(q, (student_id, student_year, db_sem), fetch=True)
            
            grand_total = 0
            count = 0
            
            if rows:
                for r in rows:
                    # r: subj, mid, fin, ass, quiz, total
                    subj = r[0]
                    # Handle Nones
                    vals = [x if x is not None else 0 for x in r[1:6]]
                    
                    # Recalculate Total for display since it's a generated column (or might be missing in query if we didn't calculate)
                    # Use the DB returned total if available, else calc
                    tot = vals[4] if r[5] is not None else sum(vals[0:4])
                    
                    # Calculate simple letter grade
                    grade_result = calculate_grade(tot)
                    letter = grade_result[0] if isinstance(grade_result, (list, tuple)) else grade_result
                    
                    tree.insert("", "end", values=(subj, vals[0], vals[1], vals[2], vals[3], tot, letter))

                    
                    grand_total += tot
                    count += 1
                
                # Summary Footer
                avg = grand_total / count if count > 0 else 0
                summary = f"Total Subjects: {count}   |   Average Score: {avg:.2f}"
                tk.Label(rep, text=summary, font=FONTS['bold'], bg='white', fg=COLORS['primary']).pack(pady=20)
                
            else:
                tk.Label(rep, text="No results found for this semester.", font=FONTS['normal'], bg='white', fg='red').pack(pady=20)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load report: {e}")
            
        tk.Button(rep, text="Close Report", command=rep.destroy, bg=COLORS['danger'], fg='white', font=FONTS['bold']).pack(pady=10)

    def load_students(self, event=None):
        grade = self.selected_grade.get()
        if not grade: return
        
        self.tree.delete(*self.tree.get_children())
        
        # Query based on STUDENT_REGISTRATIONS only, as requested
        # Displaying basic info: fn, ln, gender, grade_level, academic_year, semester
        query = """
            SELECT student_id, first_name, last_name, gender, grade_level, academic_year, semester 
            FROM student_registrations
            WHERE grade_level = %s AND registration_status = 'Registered'
        """
        
        try:
            students = execute_query(query, (grade,), fetch=True)
            if students:
                for s in students:
                    self.tree.insert("", "end", values=s)
            else:
                messagebox.showinfo("Info", "No students registered for this grade.")
                
            # Pre-load subjects for this grade for the popup to use
            self.load_subjects_for_grade(grade)
                
        except Exception as e:
            messagebox.showerror("Error", f"Database Error: {e}")

    def load_subjects_for_grade(self, grade):
        """Pre-fetch subjects to populate the popup later"""
        # Strict assignment check
        self.available_subjects = self.get_assigned_subjects(grade)

    def open_result_popup(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Please select a student from the list to enter results.")
            return

        item = self.tree.item(selected[0])
        # values: student_id, first, last, gender, grade, year, semester
        student_id = item['values'][0]
        student_name = f"{item['values'][1]} {item['values'][2]}"
        grade = self.selected_grade.get()
        student_year = item['values'][5]
        student_sem = item['values'][6] # This is registration semester
        
        res_table = self.get_table_name(grade)

        # Create Popup
        pop = tk.Toplevel(self.window)
        pop.title(f"Enter Result: {student_name}")
        pop.geometry("500x600")
        center_window(pop, 500, 600)
        pop.configure(bg='white')
        
        # Title
        tk.Label(pop, text=f"Insert Result for {student_name}", font=FONTS['bold'], bg='white', fg=COLORS['primary']).pack(pady=15)
        
        # Subject & Semester Selection Frame
        sel_frame = tk.Frame(pop, bg='white')
        sel_frame.pack(pady=10, padx=20, fill='x')
        
        # Subject
        tk.Label(sel_frame, text="Subject:", bg='white', font=FONTS['normal']).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        subj_var = tk.StringVar()
        subj_cb = ttk.Combobox(sel_frame, textvariable=subj_var, values=self.available_subjects, state="readonly", width=25)
        subj_cb.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Semester (Allow override or default to student's current)
        tk.Label(sel_frame, text="Semester:", bg='white', font=FONTS['normal']).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        sem_var = tk.StringVar(value=student_sem if student_sem in ['I', 'II', '1', '2'] else 'I')
        sem_cb = ttk.Combobox(sel_frame, textvariable=sem_var, values=['I', 'II'], state="readonly", width=10)
        sem_cb.grid(row=1, column=1, padx=5, pady=5, sticky='w')

        # Academic Year
        tk.Label(sel_frame, text="Academic Year:", bg='white', font=FONTS['normal']).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        year_var = tk.StringVar(value=ACADEMIC_YEAR) # Default to system current
        year_entry = ttk.Entry(sel_frame, textvariable=year_var, width=15)
        year_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')

        # Marks Frame
        marks_frame = tk.Frame(pop, bg='white', relief='groove', bd=1)
        marks_frame.pack(pady=20, padx=20, fill='both', expand=True)

        entries = {}
        fields = [("Mid Term (20%)", "mid"), ("Final Exam (50%)", "final"), ("Assignment (15%)", "assignment"), ("Quiz (15%)", "quiz")]
        
        for i, (label, key) in enumerate(fields):
            tk.Label(marks_frame, text=label, bg='white', font=FONTS['normal']).grid(row=i, column=0, padx=20, pady=10, sticky='e')
            ent = ttk.Entry(marks_frame, width=10)
            ent.insert(0, "0")
            ent.grid(row=i, column=1, padx=20, pady=10, sticky='w')
            entries[key] = ent
        
        # Function to load existing data when Subject/Semester changes
        def load_existing(*args):
            s_subj = subj_var.get()
            s_sem = sem_var.get()
            if not s_subj: return
            
            # Map sem '1'->'I' if needed
            db_sem = 'I' if s_sem == '1' else ('II' if s_sem == '2' else s_sem)
            
            query = f"""
                SELECT mid, final, assignment, quiz 
                FROM {res_table} 
                WHERE student_id = %s AND subject_name = %s AND semester = %s AND academic_year = %s
            """
            try:
                res = execute_query(query, (student_id, s_subj, db_sem, year_var.get()), fetch=True, fetch_one=True)
                if res:
                    entries['mid'].delete(0, 'end'); entries['mid'].insert(0, res[0])
                    entries['final'].delete(0, 'end'); entries['final'].insert(0, res[1])
                    entries['assignment'].delete(0, 'end'); entries['assignment'].insert(0, res[2])
                    entries['quiz'].delete(0, 'end'); entries['quiz'].insert(0, res[3])
                else:
                    # Reset
                    for e in entries.values():
                        e.delete(0, 'end')
                        e.insert(0, "0")
            except Exception as e:
                print(f"Fetch error: {e}")

        subj_cb.bind("<<ComboboxSelected>>", load_existing)
        sem_cb.bind("<<ComboboxSelected>>", load_existing)

        def save():
            s_subj = subj_var.get()
            s_sem = sem_var.get()
            s_year = year_var.get()
            
            if not s_subj:
                messagebox.showwarning("Required", "Please select a Subject.")
                return

            try:
                # Calculate Total
                mid = float(entries['mid'].get())
                final = float(entries['final'].get())
                ass = float(entries['assignment'].get())
                quiz = float(entries['quiz'].get())
                
                total = mid + final + ass + quiz
                
                # Check limits
                if total > 100:
                    messagebox.showwarning("Invalid", f"Total score {total} exceeds 100.")
                    return

                db_sem = 'I' if s_sem == '1' else ('II' if s_sem == '2' else s_sem)
                
                # Check if exists
                check_q = f"SELECT result_id FROM {res_table} WHERE student_id=%s AND subject_name=%s AND semester=%s AND academic_year=%s"
                existing = execute_query(check_q, (student_id, s_subj, db_sem, s_year), fetch=True, fetch_one=True)
                
                if existing:
                    res_id = existing[0]
                    update_q = f"""
                        UPDATE {res_table} 
                        SET mid=%s, final=%s, assignment=%s, quiz=%s, result_date=NOW(), inserted_by=%s
                        WHERE result_id=%s
                    """
                    execute_query(update_q, (mid, final, ass, quiz, self.user_id, res_id))
                else:
                    insert_q = f"""
                        INSERT INTO {res_table} 
                        (student_id, subject_name, mid, final, assignment, quiz, semester, academic_year, result_date, inserted_by)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), %s)
                    """
                    execute_query(insert_q, (student_id, s_subj, mid, final, ass, quiz, db_sem, s_year, self.user_id))
                
                messagebox.showinfo("Success", "Result Saved Successfully!")
                pop.destroy()
                
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numeric values.")
            except Exception as e:
                messagebox.showerror("Error", f"Save Failed: {e}")

        tk.Button(pop, text="💾 SAVE RESULT", command=save, bg=COLORS['success'], fg='white', font=FONTS['bold'], width=30, height=2).pack(pady=20)

