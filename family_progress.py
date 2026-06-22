"""
Family Progress & Results - Unified Analytics Dashboard
Allows guardians to view detailed academic performance and history for linked students.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import (
    execute_query, center_window, calculate_gpa, calculate_grade, 
    normalize_grade_to_table, get_cumulative_performance
)
import re

class StudentPerformanceDashboard:
    def __init__(self, user_id, family_id=None, linked_students=None, student_lookup=None):
        self.user_id = user_id
        self.family_id = family_id
        self.linked_students = linked_students or []
        
        # Admin / Lookup override
        if student_lookup:
            q = """
                SELECT registration_id as id, student_id, first_name, last_name, grade_level 
                FROM student_registrations 
                WHERE student_id = %s
                UNION
                SELECT id, student_id, first_name, last_name, NULL as grade_level 
                FROM applications 
                WHERE student_id = %s OR id = %s
                LIMIT 1
            """
            student = execute_query(q, (student_lookup, student_lookup, student_lookup), fetch=True, fetch_one=True)
            if student: self.linked_students = [student]
        
        if not self.linked_students:
            if student_lookup:
                messagebox.showerror("Error", f"No records found for Student ID: {student_lookup}")
            elif self.family_id:
                messagebox.showwarning("No Data", "No linked students found for this profile.")
            return

        # State management
        self.active_student_idx = 0
        self.selected_grade = tk.StringVar()
        self.selected_semester = tk.StringVar(value="1")
        
        self.window = tk.Toplevel()
        self.window.title("Guardian Academic Portal")
        self.window.geometry("1200x800")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 800)
        
        self.create_ui()
    
    def create_ui(self):
        self.course_data = {}
        
        # --- SIDEBAR (Student Selector) ---
        # Hide sidebar if single student lookup (Admin view)
        show_sidebar = len(self.linked_students) > 1 or self.family_id is not None
        
        if show_sidebar:
            sidebar = tk.Frame(self.window, bg=COLORS['primary'], width=300)
            sidebar.pack(side="left", fill="y")
            sidebar.pack_propagate(False)

            tk.Label(sidebar, text="MY STUDENTS", bg=COLORS['primary'], fg=COLORS['info'], 
                     font=("Inter", 10, "bold"), pady=30).pack()

            self.student_listbox = tk.Listbox(sidebar, bg=COLORS['primary'], fg=COLORS['white'],
                                           font=("Inter", 11), bd=0, highlightthickness=0,
                                           selectbackground=COLORS['accent'], selectborderwidth=0,
                                           activestyle='none')
            self.student_listbox.pack(fill="both", expand=True, padx=10)
            
            for s in self.linked_students:
                self.student_listbox.insert("end", f"  👤 {s[2]} {s[3]}  ")
            
            self.student_listbox.bind("<<ListboxSelect>>", self.on_student_change)
            self.student_listbox.select_set(0)
            
            # Mouse wheel for sidebar
            self.student_listbox.bind("<MouseWheel>", self._on_mouse_wheel)
            self.student_listbox.bind("<Button-4>", self._on_mouse_wheel)
            self.student_listbox.bind("<Button-5>", self._on_mouse_wheel)

            tk.Button(sidebar, text="✖  Close Dashboard", bg="#1e293b", fg=COLORS['white'],
                      font=("Inter", 10, "bold"), bd=0, pady=20, cursor="hand2", command=self.window.destroy).pack(side="bottom", fill="x")

        # --- MAIN CONTENT ---
        self.main_area = tk.Frame(self.window, bg=COLORS['background'])
        self.main_area.pack(side="right" if show_sidebar else "top", fill="both", expand=True)

        # Header Bar
        header = tk.Frame(self.main_area, bg=COLORS['white'], height=70)
        header.pack(fill="x")
        
        self.header_label = tk.Label(header, text="Academic Progress Report", bg=COLORS['white'], 
                                   fg=COLORS['text_dark'], font=("Outfit", 18, "bold"))
        self.header_label.pack(side="left", padx=30, pady=20)
        
        # Controls Bar (History & Semester)
        controls = tk.Frame(self.main_area, bg=COLORS['white'], pady=15)
        controls.pack(fill="x", padx=30, pady=20)

        tk.Label(controls, text="View Records for Grade:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=(20, 10))
        self.grade_cb = ttk.Combobox(controls, textvariable=self.selected_grade, state="readonly", width=20)
        self.grade_cb.pack(side="left")
        self.grade_cb.bind("<<ComboboxSelected>>", lambda e: self.load_results())

        tk.Label(controls, text="Semester:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=(30, 10))
        for sem in [("Semester I", "1"), ("Semester II", "2")]:
            rb = tk.Radiobutton(controls, text=sem[0], variable=self.selected_semester, value=sem[1], 
                                bg=COLORS['white'], font=FONTS['normal'], command=self.load_results)
            rb.pack(side="left", padx=10)

        tk.Button(controls, text="📑 Course Audit", bg=COLORS['info'], fg=COLORS['white'],
                  font=FONTS['normal'], command=self.show_audit, padx=15).pack(side="right", padx=20)

        # Results Grid
        self.body = tk.Frame(self.main_area, bg=COLORS['background'])
        self.body.pack(fill="both", expand=True, padx=30)

        # Metrics Row
        self.metrics_frame = tk.Frame(self.body, bg=COLORS['background'])
        self.metrics_frame.pack(fill="x", pady=(0, 20))
        
        self.metrics = {}
        for i, (label, color) in enumerate([("Average Performance", COLORS['primary']), ("Class Rank", COLORS['info']), ("GPA Status", COLORS['success'])]):
            card = tk.Frame(self.metrics_frame, bg=COLORS['white'], padx=20, pady=15)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i==0 else 10, 0))
            tk.Label(card, text=label, bg=COLORS['white'], fg=COLORS['text_light'], font=FONTS['small']).pack(anchor="w")
            self.metrics[label] = tk.Label(card, text="N/A", bg=COLORS['white'], fg=color, font=("Outfit", 20, "bold"))
            self.metrics[label].pack(anchor="w")
            self.metrics_frame.columnconfigure(i, weight=1)

        # Results Table
        table_card = tk.Frame(self.body, bg=COLORS['white'])
        table_card.pack(fill="both", expand=True)

        cols = ("Subject", "Raw Score", "Grade Point", "Letter", "Status")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", height=12)
        
        for col in cols:
            self.tree.heading(col, text=col.upper())
            w = 120
            if col == "Subject": w = 350
            self.tree.column(col, width=w, anchor="center" if col != "Subject" else "w")
        
        self.tree.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        self.tree.bind("<Double-1>", lambda e: self.show_details())
        
        # Mouse wheel for tree
        self.tree.bind("<MouseWheel>", self._on_tree_mouse_wheel)
        self.tree.bind("<Button-4>", self._on_tree_mouse_wheel)
        self.tree.bind("<Button-5>", self._on_tree_mouse_wheel)

        # Load initial data
        self.update_student_context()

    def _on_mouse_wheel(self, event):
        """Handle mouse wheel for Listbox"""
        if event.num == 4:
            self.student_listbox.yview_scroll(-1, "units")
        elif event.num == 5:
            self.student_listbox.yview_scroll(1, "units")
        else:
            self.student_listbox.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_tree_mouse_wheel(self, event):
        """Handle mouse wheel for Treeview"""
        if event.num == 4:
            self.tree.yview_scroll(-1, "units")
        elif event.num == 5:
            self.tree.yview_scroll(1, "units")
        else:
            self.tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_student_change(self, event):
        sel = self.student_listbox.curselection()
        if sel:
            self.active_student_idx = sel[0]
            self.update_student_context()

    def update_student_context(self):
        student = self.linked_students[self.active_student_idx]
        self.header_label.config(text=f"Progress: {student[2]} {student[3]}")
        
        # Populate grades for this student
        # Fallback to current grade from application record
        current_g = student[4]
        # student[1] is the string student_id (e.g., STU20260001) used in result tables
        q = "SELECT DISTINCT grade_level FROM student_registrations WHERE student_id=%s"
        history = execute_query(q, (student[1],), fetch=True)
        grades = [r[0] for r in history] if history else [current_g]
        if current_g not in grades: grades.append(current_g)
        
        self.grade_cb['values'] = sorted(list(set(grades)))
        self.selected_grade.set(current_g)
        self.load_results()

    def load_results(self):
        student = self.linked_students[self.active_student_idx]
        grade = self.selected_grade.get()
        semester = self.selected_semester.get()
        db_sem = 'I' if semester == "1" else 'II'
        
        table = normalize_grade_to_table(grade)
        self.tree.delete(*self.tree.get_children())
        self.course_data = {}
        
        if not table: return
        
        # Robust ID matching
        clean_id = student[1].strip()
        alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id

        query = f"""
            SELECT subject_name, mid, final, assignment, quiz, total 
            FROM `{table}` 
            WHERE (student_id = %s OR student_id = %s) AND academic_year = %s AND semester = %s
            ORDER BY subject_name ASC
        """
        
        try:
            # 1. Determine target year: Check specific registration for this grade first
            year_q = "SELECT academic_year FROM student_registrations WHERE (student_id = %s OR student_id = %s) AND grade_level = %s LIMIT 1"
            year_res = execute_query(year_q, (clean_id, alt_id, grade), fetch=True, fetch_one=True)
            target_year = year_res[0] if year_res else ACADEMIC_YEAR
            
            # Initial fetch
            results = execute_query(query, (clean_id, alt_id, target_year, db_sem), fetch=True)

            # 2. Aggressive Fallback: If no results for the "registered" year, find ANY year with data in this table
            if not results:
                fix_yr_q = f"SELECT academic_year FROM `{table}` WHERE (student_id = %s OR student_id = %s) AND semester = %s ORDER BY academic_year DESC LIMIT 1"
                fix_yr_res = execute_query(fix_yr_q, (clean_id, alt_id, db_sem), fetch=True, fetch_one=True)
                if fix_yr_res:
                    target_year = fix_yr_res[0]
                    results = execute_query(query, (clean_id, alt_id, target_year, db_sem), fetch=True)
            if results:
                sums = 0
                gpa_pts = []
                for r in results:
                    tot = float(r[5] or 0)
                    g_info = calculate_grade(tot)
                    status = "✅ PASS" if tot >= 50 else "❌ FAIL"
                    self.tree.insert("", "end", values=(r[0], f"{tot:.1f}%", f"{g_info[1]:.1f}", g_info[0], status))
                    
                    self.course_data[r[0]] = {'mid':r[1], 'final':r[2], 'assignment':r[3], 'quiz':r[4], 'total':tot, 'grade':g_info[0]}
                    sums += tot
                    gpa_pts.append((g_info[1], 3))

                avg = sums / len(results)
                gpa = calculate_gpa(gpa_pts)
                
                self.metrics["Average Performance"].config(text=f"{avg:.1f}%")
                self.metrics["GPA Status"].config(text=f"{gpa:.2f}")
                
                # Simple rank calculation
                rank_q = f"SELECT AVG(total) as a FROM `{table}` WHERE academic_year = %s AND semester = %s GROUP BY student_id HAVING a > %s"
                higher = execute_query(rank_q, (ACADEMIC_YEAR, db_sem, avg), fetch=True)
                self.metrics["Class Rank"].config(text=f"#{len(higher)+1 if higher is not None else 1}")
            else:
                for m in self.metrics.values(): m.config(text="N/A")
        except Exception as e:
            print(f"Family Analytics Error: {e}")

    def show_details(self):
        sel = self.tree.selection()
        if not sel: return
        subj = self.tree.item(sel[0])['values'][0]
        data = self.course_data.get(subj)
        if not data: return
        
        pop = tk.Toplevel(self.window)
        pop.title(f"Detailed Analytics: {subj}")
        pop.geometry("450x550")
        center_window(pop, 450, 550)
        pop.configure(bg='white')
        
        tk.Label(pop, text=subj, font=("Outfit", 18, "bold"), bg='white', fg=COLORS['primary']).pack(pady=(30, 10))
        
        grid = tk.Frame(pop, bg='white', pady=20)
        grid.pack(fill='both', padx=60)
        
        for name, val, full, color in [("Mid-Term", data['mid'], 20, COLORS['info']), 
                                       ("Final Exam", data['final'], 50, COLORS['primary']), 
                                       ("Assignment", data['assignment'], 15, "orange"), 
                                       ("Quiz", data['quiz'], 15, "purple")]:
            row = tk.Frame(grid, bg='white', pady=10)
            row.pack(fill='x')
            tk.Label(row, text=name, bg='white', font=FONTS['bold']).pack(side='left')
            tk.Label(row, text=f"{val}/{full}", bg='white', fg=color, font=FONTS['bold']).pack(side='right')
            
            bar = tk.Frame(grid, bg=COLORS['border_light'], height=6)
            bar.pack(fill='x', pady=(0, 10))
            bar.pack_propagate(False)
            if val and val > 0: tk.Frame(bar, bg=color, width=int((val/full)*330)).pack(side='left', fill='y')

        tk.Label(pop, text=f"Cumulative: {data['total']}%", font=("Outfit", 22, "bold"), bg='white', fg=COLORS['success']).pack(pady=20)
        tk.Button(pop, text="Done", command=pop.destroy, bg=COLORS['secondary'], fg='white', width=15).pack(pady=10)

    def show_detailed_breakdown_ext(self, parent, subj):
        data = self.course_data.get(subj)
        if not data: return
        
        pop = tk.Toplevel(parent)
        pop.title(f"Detailed Analytics: {subj}")
        pop.geometry("450x550")
        center_window(pop, 450, 550)
        pop.configure(bg='white')
        
        tk.Label(pop, text=subj, font=("Outfit", 18, "bold"), bg='white', fg=COLORS['primary']).pack(pady=(30, 10))
        
        grid = tk.Frame(pop, bg='white', pady=20)
        grid.pack(fill='both', padx=60)
        
        f_map = [("Mid-Term", data['mid'], 20, COLORS['info']), 
                 ("Final Exam", data['final'], 50, COLORS['primary']), 
                 ("Assignment", data.get('assignment', data.get('ass', 0)), 15, "orange"), 
                 ("Quiz", data['quiz'], 15, "purple")]
        
        for name, val, full, color in f_map:
            row = tk.Frame(grid, bg='white', pady=10)
            row.pack(fill='x')
            tk.Label(row, text=name, bg='white', font=FONTS['bold']).pack(side='left')
            tk.Label(row, text=f"{val}/{full}", bg='white', fg=color, font=FONTS['bold']).pack(side='right')
            
            bar = tk.Frame(grid, bg=COLORS['border_light'], height=6)
            bar.pack(fill='x', pady=(0, 10))
            bar.pack_propagate(False)
            if val and val > 0: tk.Frame(bar, bg=color, width=int((val/full)*330)).pack(side='left', fill='y')

        tk.Label(pop, text=f"Cumulative: {data['total']}%", font=("Outfit", 22, "bold"), bg='white', fg=COLORS['success']).pack(pady=20)
        tk.Button(pop, text="Done", command=pop.destroy, bg=COLORS['secondary'], fg='white', width=15).pack(pady=10)

    def show_audit(self):
        grade = self.selected_grade.get()
        student = self.linked_students[self.active_student_idx]
        
        # 1. Get required subjects from master grade table
        result_table = normalize_grade_to_table(grade)
        if not result_table: 
            messagebox.showerror("Error", "Invalid grade selection.")
            return
        
        # Mapping result_grade_1 -> grade_1
        master_table = result_table.replace("result_", "")
        
        try:
            req_query = f"SELECT subject_name FROM `{master_table}`"
            required_res = execute_query(req_query, fetch=True)
            required = [r[0] for r in required_res] if required_res else []
            
            if not required:
                messagebox.showinfo("No Data", f"No master subject list found for {grade}.")
                return

            # 2. Get student's current results for this grade/semester/year
            # (We use self.course_data which is already filtered by current semester)
            taken = list(self.course_data.keys())
            
            # Create Audit Window
            audit_win = tk.Toplevel(self.window)
            audit_win.title(f"Course Audit - {student[2]} {student[3]}")
            audit_win.geometry("900x650") # Increased width
            center_window(audit_win, 900, 650)
            audit_win.configure(bg='white')
            
            # Header
            header = tk.Frame(audit_win, bg=COLORS['primary'], pady=15)
            header.pack(fill="x")
            tk.Label(header, text=f"COURSE AUDIT: {grade.upper()}", font=("Outfit", 14, "bold"), bg=COLORS['primary'], fg='white').pack()
            
            # Info
            info = tk.Frame(audit_win, bg='white', pady=15)
            info.pack(fill="x", padx=30)
            tk.Label(info, text=f"Student: {student[2]} {student[3]} ({student[1]})", font=FONTS['bold'], bg='white').pack(anchor="w")
            tk.Label(info, text=f"Academic Year: {ACADEMIC_YEAR} | Sem: {self.selected_semester.get()}", font=FONTS['normal'], bg='white', fg=COLORS['text_light']).pack(anchor="w")

            # Scrollable list
            frame = tk.Frame(audit_win, bg='white', padx=30)
            frame.pack(fill="both", expand=True)
            
            cols = ("Subject", "Status", "Mid", "Final", "Assign", "Quiz", "Total")
            atree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
            
            atree.heading("Subject", text="REQUIRED SUBJECT")
            atree.heading("Status", text="STATUS")
            atree.heading("Mid", text="MID")
            atree.heading("Final", text="FINAL")
            atree.heading("Assign", text="ASSIGN")
            atree.heading("Quiz", text="QUIZ")
            atree.heading("Total", text="TOTAL")
            
            atree.column("Subject", width=250)
            atree.column("Status", width=110, anchor="center")
            atree.column("Mid", width=70, anchor="center")
            atree.column("Final", width=70, anchor="center")
            atree.column("Assign", width=70, anchor="center")
            atree.column("Quiz", width=70, anchor="center")
            atree.column("Total", width=70, anchor="center")
            
            atree.pack(side="left", fill="both", expand=True)
            
            sb = ttk.Scrollbar(frame, orient="vertical", command=atree.yview)
            atree.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            
            # Tags for coloring
            atree.tag_configure("missing", foreground="#dc2626")
            atree.tag_configure("completed", foreground="#16a34a")
            
            count_taken = 0
            for sub in sorted(required):
                if sub in taken:
                    status = "✅ COMPLETED"
                    d = self.course_data[sub]
                    score_vals = (sub, status, f"{d['mid']:.0f}", f"{d['final']:.0f}", 
                                f"{d['assignment']:.0f}", f"{d['quiz']:.0f}", f"{d['total']:.1f}%")
                    tag = "completed"
                    count_taken += 1
                else:
                    status = "⭕ MISSING"
                    score_vals = (sub, status, "-", "-", "-", "-", "N/A")
                    tag = "missing"
                
                atree.insert("", "end", values=score_vals, tags=(tag,))
            
            def on_double_click(e):
                sel = atree.selection()
                if not sel: return
                subj = atree.item(sel[0])['values'][0]
                if subj in self.course_data:
                    self.show_detailed_breakdown_ext(audit_win, subj)

            atree.bind("<Double-1>", on_double_click)
            
            # Summary Footer
            footer = tk.Frame(audit_win, bg=COLORS['background'], pady=20)
            footer.pack(fill="x")
            
            perc = (count_taken / len(required) * 100) if required else 0
            tk.Label(footer, text=f"Completion Score: {perc:.1f}%", font=("Outfit", 14, "bold"), 
                     bg=COLORS['background'], fg=COLORS['primary']).pack()
            tk.Label(footer, text=f"({count_taken} of {len(required)} subjects recorded)", 
                     font=FONTS['small'], bg=COLORS['background']).pack()

            tk.Button(audit_win, text="🔍 View Subject Details", command=lambda: on_double_click(None), bg=COLORS['info'], fg='white', width=20, pady=8).pack(pady=5)
            tk.Button(audit_win, text="Close Audit", command=audit_win.destroy, bg=COLORS['secondary'], fg='white', width=15, pady=8).pack(pady=5)

        except Exception as e:
            messagebox.showerror("Audit Error", f"Could not generate audit: {e}")

class FamilyProgress(StudentPerformanceDashboard):
    def __init__(self, user_id, family_id, linked_students):
        super().__init__(user_id, family_id=family_id, linked_students=linked_students)

class FamilyResults(FamilyProgress): pass
class StudentAudit(StudentPerformanceDashboard): pass
