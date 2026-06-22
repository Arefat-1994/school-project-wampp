"""
Admin Results - View All Student Results
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import execute_query, center_window, normalize_grade_to_table, score_to_grade

class AdminResults:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Admin - View All Results")
        self.window.geometry("1100x750")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 750)
        
        # Track selections
        self.selected_grade = tk.StringVar()
        self.selected_semester = tk.StringVar(value="1")
        self.selected_subject = tk.StringVar()
        
        self.create_ui()
    
    def create_ui(self):
        self.tree_items_data = {}
        
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="Academic Performance Insights", bg=COLORS['primary'], fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Filter Frame (Top)
        filter_frame = tk.LabelFrame(self.window, text="Select Context", bg=COLORS['background'], font=FONTS['bold'])
        filter_frame.pack(fill="x", padx=20, pady=10)
        
        # Grade Selection
        tk.Label(filter_frame, text="Grade:", bg=COLORS['background']).pack(side="left", padx=10, pady=10)
        grade_levels = [
            "KG O", "KG 1", "KG 2", "KG 3",
            "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", 
            "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10",
            "Grade 11 Natural", "Grade 11 Social", "Grade 12 Natural", "Grade 12 Social"
        ]
        self.grade_cb = ttk.Combobox(filter_frame, textvariable=self.selected_grade, values=grade_levels, state="readonly", width=15)
        self.grade_cb.pack(side="left", padx=10)
        self.grade_cb.bind("<<ComboboxSelected>>", self.on_grade_select)

        # Semester Selection
        tk.Label(filter_frame, text="Semester:", bg=COLORS['background']).pack(side="left", padx=10, pady=10)
        sem_cb = ttk.Combobox(filter_frame, textvariable=self.selected_semester, values=["1", "2"], state="readonly", width=5)
        sem_cb.pack(side="left", padx=10)
        sem_cb.bind("<<ComboboxSelected>>", self.load_students)
        
        # Subject Selection
        tk.Label(filter_frame, text="Subject:", bg=COLORS['background']).pack(side="left", padx=10, pady=10)
        self.subject_cb = ttk.Combobox(filter_frame, textvariable=self.selected_subject, state="readonly", width=25)
        self.subject_cb.pack(side="left", padx=10)
        self.subject_cb.bind("<<ComboboxSelected>>", self.load_students)
        
        tk.Button(filter_frame, text="🔍 VIEW RESULTS", command=self.load_students, bg=COLORS['info'], fg='white', font=FONTS['bold']).pack(side="left", padx=15)
        
        # Stats Button
        tk.Button(filter_frame, text="📊 STATISTICS", command=self.show_statistics, bg=COLORS['success'], fg='white', font=FONTS['bold']).pack(side="left", padx=10)

        # Main Table Area
        self.tree_frame = tk.Frame(self.window, bg=COLORS['background'])
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        columns = ("Student ID", "Full Name", "Mid", "Final", "Assign", "Quiz", "Total", "Grade", "Date")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            w = 200 if "Name" in col else 80
            self.tree.column(col, width=w, anchor="center")
            
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse Wheel Support
        self.tree.bind("<MouseWheel>", lambda e: self.tree.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.tree.bind("<Button-4>", lambda e: self.tree.yview_scroll(-1, "units"))
        self.tree.bind("<Button-5>", lambda e: self.tree.yview_scroll(1, "units"))
        
        # Bottom Buttons
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(btn_frame, text="👤 View Submitter Info", command=self.view_submitter_info, bg=COLORS['warning'], fg='white', font=FONTS['bold']).pack(side="left", padx=5)
        tk.Button(btn_frame, text="📋 Course Audit", command=self.student_audit, bg="#673AB7", fg='white', font=FONTS['bold']).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Close", command=self.window.destroy, bg=COLORS['danger'], fg='white', font=FONTS['bold'], width=10).pack(side="right", padx=5)

    def show_statistics(self):
        grade = self.selected_grade.get()
        subject = self.selected_subject.get()
        
        if not grade or not subject:
            messagebox.showwarning("Incomplete", "Please select Grade and Subject first.")
            return

        res_table = self.get_table_name(grade)
        # Fetch all scores for this class
        query = f"SELECT total FROM {res_table} WHERE subject_name = %s AND academic_year = %s"
        scores = execute_query(query, (subject, ACADEMIC_YEAR), fetch=True)
        
        if not scores:
            messagebox.showinfo("No Data", "No results found to calculate statistics.")
            return

        total_students = len(scores)
        pass_count = 0
        fail_count = 0
        grade_dist = {} # { 'A+': count, 'A': count, ... }
        
        from config import score_to_grade
        for r in scores:
            score = r[0] or 0
            grade_letter = score_to_grade(score)
            grade_dist[grade_letter] = grade_dist.get(grade_letter, 0) + 1
            if score >= 50: # Assuming 50 is passing
                pass_count += 1
            else:
                fail_count += 1

        pass_rate = (pass_count / total_students * 100) if total_students > 0 else 0
        
        # Create Stat Popup
        pop = tk.Toplevel(self.window)
        pop.title(f"Statistics: {grade} - {subject}")
        pop.geometry("500x600")
        center_window(pop, 500, 600)
        pop.configure(bg='white')
        
        tk.Label(pop, text=f"Performance Summary", font=FONTS['header'], bg='white', fg=COLORS['primary']).pack(pady=20)
        tk.Label(pop, text=f"{subject} | {grade}", font=FONTS['subheader'], bg='white').pack()
        
        stats_frame = tk.Frame(pop, bg='white', pady=20)
        stats_frame.pack(fill='x', padx=40)
        
        # Highlight Stats
        h_frame = tk.Frame(stats_frame, bg=COLORS['background'], padx=15, pady=15)
        h_frame.pack(fill='x', pady=10)
        
        tk.Label(h_frame, text=f"Pass Rate: {pass_rate:.1f}%", font=("Segoe UI", 16, "bold"), fg=COLORS['success'], bg=COLORS['background']).pack()
        tk.Label(h_frame, text=f"Total Students: {total_students} | Passed: {pass_count} | Failed: {fail_count}", bg=COLORS['background']).pack()

        # Grade Distribution Table
        tk.Label(stats_frame, text="Grade Distribution", font=FONTS['bold'], bg='white').pack(pady=(20, 10))
        
        for g_name in ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F']:
            count = grade_dist.get(g_name, 0)
            p = (count/total_students*100) if total_students > 0 else 0
            
            row = tk.Frame(stats_frame, bg='white')
            row.pack(fill='x', pady=2)
            tk.Label(row, text=g_name, width=5, anchor='w', bg='white', font=FONTS['bold']).pack(side='left')
            
            # Simple bar
            bar_bg = COLORS['primary'] if g_name.startswith('A') or g_name.startswith('B') else (COLORS['warning'] if g_name.startswith('C') else COLORS['danger'])
            bar_container = tk.Frame(row, bg='#f0f0f0', width=200, height=15)
            bar_container.pack(side='left', padx=10)
            bar_container.pack_propagate(False)
            if p > 0:
                tk.Frame(bar_container, bg=bar_bg, width=int(p*2), height=15).pack(side='left')
            
            tk.Label(row, text=f"{count} ({p:.1f}%)", bg='white').pack(side='left')

        tk.Button(pop, text="Close", command=pop.destroy, bg=COLORS['secondary'], fg='white', width=15).pack(pady=30)

    def load_students(self, event=None):
        grade = self.selected_grade.get()
        subject = self.selected_subject.get()
        semester = self.selected_semester.get()
        db_sem = 'I' if semester == "1" else 'II'

        if not grade or not subject: return

        self.tree.delete(*self.tree.get_children())
        self.tree_items_data = {}
        res_table = self.get_table_name(grade)
        
        from config import score_to_grade
        query = f"""
            SELECT 
                r.student_id,
                COALESCE(sr.first_name, s.first_name, a.first_name, 'Unknown'),
                COALESCE(sr.last_name, s.last_name, a.last_name, ''),
                r.mid, r.final, r.assignment, r.quiz, r.total,
                r.result_date,
                t.first_name, t.last_name, t.email, t.phone
            FROM `{res_table}` r
            LEFT JOIN student_registrations sr ON r.student_id = sr.student_id AND sr.semester = r.semester
            LEFT JOIN students s ON r.student_id = s.student_id
            LEFT JOIN applications a ON r.student_id = a.student_id
            LEFT JOIN teachers t ON r.inserted_by = t.user_id
            WHERE r.subject_name = %s AND r.academic_year = %s AND r.semester = %s
            GROUP BY r.student_id, r.subject_name, r.semester, r.academic_year
            ORDER BY r.total DESC
        """

        try:
            # First try current academic year
            results = execute_query(query, (subject, ACADEMIC_YEAR, db_sem), fetch=True)
            
            if not results:
                # If no results for current year, find most recent year for this context
                res_table = self.get_table_name(grade)
                year_q = f"SELECT academic_year FROM `{res_table}` WHERE subject_name = %s AND semester = %s ORDER BY academic_year DESC LIMIT 1"
                year_res = execute_query(year_q, (subject, db_sem), fetch=True, fetch_one=True)
                if year_res:
                    results = execute_query(query, (subject, year_res[0], db_sem), fetch=True)

            if results:
                for r in results:
                    student_name = f"{r[1]} {r[2]}"
                    submitter_name = f"{r[9]} {r[10]}" if r[9] else "System/Unknown"
                    letter_grade = score_to_grade(r[7] or 0)
                    
                    item_id = self.tree.insert("", "end", values=(r[0], student_name, r[3], r[4], r[5], r[6], r[7], letter_grade, r[8]))
                    
                    self.tree_items_data[item_id] = {
                        'teacher_name': submitter_name,
                        'email': r[11] or "N/A",
                        'phone': r[12] or "N/A"
                    }
            else:
                messagebox.showinfo("No Results", f"No results found for {grade} - {subject}")
        except Exception as e:
            messagebox.showerror("Error", f"Database Error: {e}")

    # --- Standardize missing methods ---
    def get_table_name(self, grade):
        """Standardized table mapping"""
        return normalize_grade_to_table(grade)
    def on_grade_select(self, event):
        grade = self.selected_grade.get()
        if not grade: return
        res_table = self.get_table_name(grade)
        try:
            subjects = execute_query(f"SELECT DISTINCT subject_name FROM `{res_table}`", fetch=True)
            if subjects:
                unique_subs = sorted([s[0] for s in subjects])
                self.subject_cb['values'] = unique_subs
                self.subject_cb.set("")
            else:
                self.subject_cb['values'] = []
                messagebox.showinfo("No Data", f"No results submitted yet for {grade}")
        except:
            self.subject_cb['values'] = []
            messagebox.showinfo("No Data", f"No results table exists for {grade}")

    def view_submitter_info(self):
        selected = self.tree.selection()
        if not selected: return
        data = self.tree_items_data.get(selected[0])
        if data:
            messagebox.showinfo("Submitter Info", f"Teacher: {data['teacher_name']}\nEmail: {data['email']}\nPhone: {data['phone']}")

    def student_audit(self):
        selected = self.tree.selection()
        if not selected: return
        student_id = self.tree.item(selected[0])['values'][0]
        try:
            from family_progress import StudentAudit
            StudentAudit(self.user_id, student_lookup=student_id)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open Audit: {e}")

