"""
Student Results - View Grades and Performance
Supports multiple semesters and academic history (previous grades)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import (
    execute_query, center_window, calculate_gpa, calculate_grade, 
    normalize_grade_to_table, get_cumulative_performance, process_grade_promotion
)
import re

class StudentResults:
    def __init__(self, user_id, student_id):
        self.user_id = user_id
        self.student_id = student_id
        
        # Current academic state
        self.current_grade = self.get_student_grade()
        self.selected_grade = tk.StringVar(value=self.current_grade)
        self.selected_semester = tk.StringVar(value="1")
        
        self.window = tk.Toplevel()
        self.window.title(f"Academic Records - {self.student_id}")
        self.window.geometry("1100x800")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 800)
        
        self.create_ui()
    
    def get_student_grade(self):
        """Get the student's current grade level from the database"""
        clean_id = self.student_id.strip()
        alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id
        
        # 1. From student_registrations (Current active registration)
        q = "SELECT grade_level FROM student_registrations WHERE (student_id=%s OR student_id=%s) ORDER BY registration_id DESC LIMIT 1"
        res = execute_query(q, (clean_id, alt_id), fetch=True, fetch_one=True)
        if res and res[0]: return res[0]
        
        # 2. Fallback to applications
        q2 = "SELECT selected_grade FROM applications WHERE (student_id=%s OR student_id=%s)"
        res2 = execute_query(q2, (clean_id, alt_id), fetch=True, fetch_one=True)
        if res2 and res2[0]: return res2[0]
        
        return "Grade 1"

    def get_available_grades(self):
        """Find all grade levels where this student has results recorded"""
        # This is a bit complex since results are in different tables.
        # We can look at student_registrations for a history of grade levels.
        clean_id = self.student_id.strip()
        alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id
        q = "SELECT DISTINCT grade_level FROM student_registrations WHERE (student_id=%s OR student_id=%s) ORDER BY grade_level ASC"
        res = execute_query(q, (clean_id, alt_id), fetch=True)
        grades = [r[0] for r in res] if res else []
        if self.current_grade not in grades:
            grades.append(self.current_grade)
        return sorted(list(set(grades)))

    def create_ui(self):
        self.course_data = {}
        
        # --- TOP HEADER ---
        header = tk.Frame(self.window, bg=COLORS['primary'], height=100)
        header.pack(fill="x")
        
        title_frame = tk.Frame(header, bg=COLORS['primary'])
        title_frame.pack(side="left", padx=30, pady=20)
        
        tk.Label(title_frame, text="Academic Excellence", bg=COLORS['primary'], 
                 fg=COLORS['white'], font=("Outfit", 24, "bold")).pack(anchor="w")
        tk.Label(title_frame, text="View your transcripts and progress report", bg=COLORS['primary'], 
                 fg=COLORS['info'], font=("Inter", 10)).pack(anchor="w")
        
        tk.Button(header, text="📑 Course Audit", bg=COLORS['info'], fg=COLORS['white'], font=FONTS['bold'],
                  bd=0, padx=20, pady=10, command=self.show_audit, cursor="hand2").pack(side="right", padx=10)
        
        tk.Button(header, text="Close Window", bg=COLORS['danger'], fg='white', font=FONTS['bold'], 
                 bd=0, padx=20, pady=10, command=self.window.destroy, cursor="hand2").pack(side="right", padx=30)

        # --- CONTROLS BAR (Grade & Semester) ---
        controls = tk.Frame(self.window, bg=COLORS['white'], pady=20)
        controls.pack(fill="x", padx=30, pady=(20, 0))
        
        # Grade History Selection
        tk.Label(controls, text="Academic History:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=(20, 10))
        grade_cb = ttk.Combobox(controls, textvariable=self.selected_grade, values=self.get_available_grades(), state="readonly", width=25)
        grade_cb.pack(side="left")
        grade_cb.bind("<<ComboboxSelected>>", lambda e: self.load_results())

        # Semester Toggle
        tk.Label(controls, text="Semester:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=(40, 10))
        for sem in [("I", "1"), ("II", "2")]:
            rb = tk.Radiobutton(controls, text=sem[0], variable=self.selected_semester, value=sem[1], 
                                bg=COLORS['white'], font=FONTS['normal'], command=self.load_results)
            rb.pack(side="left", padx=5)

        # --- MAIN BODY ---
        body = tk.Frame(self.window, bg=COLORS['background'])
        body.pack(fill="both", expand=True, padx=30, pady=20)

        # Left Column: Result Table
        left_col = tk.Frame(body, bg=COLORS['background'])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

        table_card = tk.Frame(left_col, bg=COLORS['white'], relief="flat")
        table_card.pack(fill="both", expand=True)

        columns = ("Subject", "Numeric Score", "Letter Grade", "Status")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=15)
        
        style = ttk.Style()
        style.configure("Treeview.Heading", font=FONTS['bold'], foreground=COLORS['text_dark'])
        style.configure("Treeview", font=FONTS['normal'], rowheight=40)

        for col in columns:
            self.tree.heading(col, text=col)
            w = 120
            if col == "Subject": w = 350
            self.tree.column(col, width=w, anchor="center" if col != "Subject" else "w")
        
        self.tree.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        
        # Mouse Wheel Support
        self.tree.bind("<MouseWheel>", lambda e: self.tree.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.tree.bind("<Button-4>", lambda e: self.tree.yview_scroll(-1, "units"))
        self.tree.bind("<Button-5>", lambda e: self.tree.yview_scroll(1, "units"))
        self.tree.bind("<Double-1>", lambda e: self.show_detailed_breakdown())
        
        # Right Column: Summary & Promotion
        right_col = tk.Frame(body, bg=COLORS['background'], width=300)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        # Summary Card
        summary_card = tk.Frame(right_col, bg=COLORS['white'], padx=20, pady=20)
        summary_card.pack(fill="x", pady=(0, 20))
        
        tk.Label(summary_card, text="Performance Summary", font=FONTS['bold'], bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w")
        
        self.avg_label = tk.Label(summary_card, text="0.0%", font=("Outfit", 28, "bold"), bg=COLORS['white'], fg=COLORS['primary'])
        self.avg_label.pack(pady=10)
        
        self.meta_label = tk.Label(summary_card, text="GPA: 0.00 | Rank: #0", bg=COLORS['white'], font=FONTS['normal'])
        self.meta_label.pack()

        # Promotion Promotion Card
        self.promo_btn = tk.Button(right_col, text="Apply for Promotion", bg=COLORS['success'], fg='white', 
                                  font=FONTS['bold'], pady=15, bd=0, cursor="hand2", command=self.handle_promotion)
        self.promo_btn.pack(fill="x")
        self.promo_btn.pack_forget() # Hide by default

        self.promo_desc = tk.Label(right_col, text="Promotion is available after finishing\nboth Semester I and II with 50% average.", 
                                  bg=COLORS['background'], fg=COLORS['text_light'], font=FONTS['small'], pady=10)
        self.promo_desc.pack(fill="x")

        self.load_results()

    def load_results(self):
        grade = self.selected_grade.get()
        table = normalize_grade_to_table(grade)
        
        self.tree.delete(*self.tree.get_children())
        self.course_data = {}
        
        if not table: return
        
        semester = self.selected_semester.get()
        db_sem = 'I' if semester == "1" else 'II'
        
        # Robust ID matching
        clean_id = self.student_id.strip()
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
                grand_total = 0
                gpa_points = []
                
                for r in results:
                    subj = r[0]
                    vals = [float(x) if x is not None else 0.0 for x in r[1:6]]
                    tot = vals[4]
                    
                    res_grade = calculate_grade(tot)
                    letter = res_grade[0]
                    point = res_grade[1]
                    status = "PASSED" if tot >= 50 else "FAILED"
                    clr = COLORS['success'] if tot >= 50 else COLORS['danger']
                    
                    self.course_data[subj] = {
                        'mid': vals[0], 'final': vals[1], 'assignment': vals[2], 
                        'quiz': vals[3], 'total': tot, 'letter': letter
                    }
                    
                    self.tree.insert("", "end", values=(subj, f"{tot:.1f}%", letter, status))
                    
                    grand_total += tot
                    gpa_points.append((point, 3))
                
                avg = grand_total / len(results)
                gpa = calculate_gpa(gpa_points)
                
                self.avg_label.config(text=f"{avg:.1f}%")
                
                # Fetch Rank (Consistent with Family Portal)
                rank_q = f"SELECT AVG(total) as a FROM `{table}` WHERE academic_year = %s AND semester = %s GROUP BY student_id HAVING a > %s"
                higher = execute_query(rank_q, (ACADEMIC_YEAR, db_sem, avg), fetch=True)
                rank_text = f"#{len(higher)+1 if higher is not None else 1}"
                
                self.meta_label.config(text=f"GPA: {gpa:.2f} | Rank: {rank_text} | Courses: {len(results)}")
                
                # Check promotion eligibility
                self.check_promotion_eligibility()
            else:
                self.avg_label.config(text="0.0%")
                self.meta_label.config(text="No data for this semester")
                self.promo_btn.pack_forget()
        except Exception as e:
            print(f"Error loading student results: {e}")

    def check_promotion_eligibility(self):
        """Check if promotion button should be shown"""
        # Only show if viewing the CURRENT grade
        if self.selected_grade.get() != self.current_grade:
            self.promo_btn.pack_forget()
            return

        perf = get_cumulative_performance(self.student_id, ACADEMIC_YEAR)
        if perf['eligible']:
            self.promo_btn.pack(fill="x", pady=10)
            self.promo_desc.config(text=f"Congratulations! Your cumulative average is {perf['average']}%.\nYou are eligible to advance to the next grade.", fg=COLORS['success'])
        else:
            self.promo_btn.pack_forget()
            self.promo_desc.config(text=f"Eligibility Status: {perf['reason']}", fg=COLORS['text_light'])

    def handle_promotion(self):
        if not messagebox.askyesno("Confirm Promotion", f"Are you sure you want to promote to the next grade level?\n\nThis will update your profile and register you for the next class."):
            return
            
        success, next_grade = process_grade_promotion(self.student_id, self.current_grade)
        if success:
            messagebox.showinfo("Success", f"Congratulations! You have been promoted to {next_grade}.\n\nPlease restart the application to see all changes.")
            self.window.destroy()
        else:
            messagebox.showerror("Failed", f"Promotion process encountered an error:\n{next_grade}")

    def show_detailed_breakdown(self):
        selected = self.tree.selection()
        if not selected: return
        subj = self.tree.item(selected[0])['values'][0]
        data = self.course_data.get(subj)
        if not data: return

        # (Reuse the breakdown popup logic from previous version, but styled premium)
        pop = tk.Toplevel(self.window)
        pop.title(f"Detailed Analysis - {subj}")
        pop.geometry("500x600")
        center_window(pop, 500, 600)
        pop.configure(bg='white')
        
        tk.Label(pop, text=subj, font=("Outfit", 20, "bold"), bg='white', fg=COLORS['primary']).pack(pady=(30, 5))
        tk.Label(pop, text="Comprehensive Result Analysis", bg='white', font=FONTS['small'], fg=COLORS['text_light']).pack()
        
        grid = tk.Frame(pop, bg='white', pady=30)
        grid.pack(fill='both', padx=50)
        
        comps = [("Mid-Term Exam", data['mid'], 20, COLORS['info']), ("Final Exam", data['final'], 50, COLORS['primary']),
                 ("Assignments", data['assignment'], 15, COLORS['warning']), ("Quizzes", data['quiz'], 15, "purple")]
        
        for name, score, weight, color in comps:
            f = tk.Frame(grid, bg='white', pady=10)
            f.pack(fill='x')
            tk.Label(f, text=name, bg='white', font=FONTS['bold']).pack(side='left')
            tk.Label(f, text=f"{score}/{weight}", bg='white', fg=color, font=FONTS['bold']).pack(side='right')
            
            bar_bg = tk.Frame(grid, bg=COLORS['border_light'], height=6)
            bar_bg.pack(fill='x', pady=(0, 15))
            bar_bg.pack_propagate(False)
            if score > 0:
                p = (score / weight) * 400
                tk.Frame(bar_bg, bg=color, width=int(p)).pack(side='left', fill='y')

        res_box = tk.Frame(pop, bg=COLORS['background'], pady=20, padx=40)
        res_box.pack(fill='x', pady=20)
        tk.Label(res_box, text=f"Total: {data['total']}%", font=("Outfit", 24, "bold"), bg=COLORS['background'], fg=COLORS['text_dark']).pack(side="left")
        tk.Label(res_box, text=f"Grade: {data['letter']}", font=("Outfit", 24, "bold"), bg=COLORS['background'], fg=COLORS['accent']).pack(side="right")

    def show_detailed_breakdown_ext(self, parent, subj):
        data = self.course_data.get(subj)
        if not data: return
        
        pop = tk.Toplevel(parent)
        pop.title(f"Detailed Analysis - {subj}")
        pop.geometry("500x650")
        center_window(pop, 500, 650)
        pop.configure(bg='white')
        
        # Header Card
        header_card = tk.Frame(pop, bg=COLORS['primary'], pady=30)
        header_card.pack(fill='x')
        tk.Label(header_card, text=subj, font=("Outfit", 22, "bold"), bg=COLORS['primary'], fg='white').pack()
        tk.Label(header_card, text="Detailed Performance Metrics", bg=COLORS['primary'], fg=COLORS['info'], font=FONTS['small']).pack()
        
        grid = tk.Frame(pop, bg='white', pady=30)
        grid.pack(fill='both', padx=50)
        
        comps = [
            ("Mid-Term Exam", data['mid'], 20, COLORS['info']), 
            ("Final Exam", data['final'], 50, COLORS['primary']),
            ("Assignments", data['assignment'], 15, "#f59e0b"), 
            ("Quizzes", data['quiz'], 15, "#8b5cf6")
        ]
        
        for name, score, weight, color in comps:
            f = tk.Frame(grid, bg='white', pady=12)
            f.pack(fill='x')
            tk.Label(f, text=name, bg='white', font=FONTS['bold'], fg=COLORS['text_dark']).pack(side='left')
            tk.Label(f, text=f"{score}/{weight}", bg='white', fg=color, font=("Outfit", 12, "bold")).pack(side='right')
            
            # Premium Progress Bar
            bar_bg = tk.Frame(grid, bg="#f1f5f9", height=8)
            bar_bg.pack(fill='x', pady=(0, 20))
            bar_bg.pack_propagate(False)
            if score > 0:
                p = (score / weight)
                tk.Frame(bar_bg, bg=color, width=int(p * 400)).pack(side='left', fill='y')

        res_box = tk.Frame(pop, bg=COLORS['background'], pady=25, padx=40)
        res_box.pack(fill='x', side="bottom", pady=0)
        
        tk.Label(res_box, text=f"Total: {data['total']}%", font=("Outfit", 26, "bold"), 
                 bg=COLORS['background'], fg=COLORS['text_dark']).pack(side="left")
        
        grade_val = data['letter']
        tk.Label(res_box, text=f"Grade: {grade_val}", font=("Outfit", 26, "bold"), 
                 bg=COLORS['background'], fg=COLORS['success'] if data['total'] >= 50 else COLORS['danger']).pack(side="right")

    def show_audit(self):
        grade = self.selected_grade.get()
        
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

            # 2. Get student's recorded subjects for this grade/semester
            taken = list(self.course_data.keys())
            
            # Create Audit Window
            audit_win = tk.Toplevel(self.window)
            audit_win.title(f"Detailed Audit - {self.student_id}")
            audit_win.geometry("950x800") 
            center_window(audit_win, 950, 800)
            audit_win.configure(bg='white')
            
            # 1. Premium Header
            header = tk.Frame(audit_win, bg=COLORS['primary'], pady=20)
            header.pack(fill="x")
            tk.Label(header, text="ACADEMIC COURSE AUDIT", font=("Outfit", 18, "bold"), bg=COLORS['primary'], fg='white').pack()
            tk.Label(header, text=f"Official Transcript - Grade: {grade.upper()} | Semester: {self.selected_semester.get()}", 
                     font=FONTS['small'], bg=COLORS['primary'], fg=COLORS['info']).pack()
            
            # 2. Analytics Metric Bar
            metrics_bar = tk.Frame(audit_win, bg='white', pady=20)
            metrics_bar.pack(fill="x", padx=30)
            
            # Calculate metrics
            avg_score = 0
            gpa_val = 0.0
            rank_text = "N/A"
            
            if self.course_data:
                all_totals = [d['total'] for d in self.course_data.values()]
                avg_score = sum(all_totals) / len(all_totals)
                
                from utils import calculate_gpa, calculate_grade
                gpa_pts = []
                for d in self.course_data.values():
                    g_info = calculate_grade(d['total'])
                    gpa_pts.append((g_info[1], 3))
                gpa_val = calculate_gpa(gpa_pts)
                
                # Fetch Rank
                semester = self.selected_semester.get()
                db_sem = 'I' if semester == "1" else 'II'
                rank_q = f"SELECT AVG(total) as a FROM `{result_table}` WHERE academic_year = %s AND semester = %s GROUP BY student_id HAVING a > %s"
                higher = execute_query(rank_q, (ACADEMIC_YEAR, db_sem, avg_score), fetch=True)
                rank_text = f"#{len(higher)+1 if higher is not None else 1}"

            metric_configs = [
                ("Average Performance", f"{avg_score:.1f}%", COLORS['primary']),
                ("Class Rank", rank_text, COLORS['info']),
                ("GPA Status", f"{gpa_val:.2f}", COLORS['success'])
            ]
            
            for name, val, color in metric_configs:
                m_card = tk.Frame(metrics_bar, bg="#f8fafc", padx=15, pady=10, relief="flat")
                m_card.pack(side="left", expand=True, fill="both", padx=5)
                tk.Label(m_card, text=name, font=("Inter", 9, "bold"), bg="#f8fafc", fg=COLORS['text_light']).pack(anchor="w")
                tk.Label(m_card, text=val, font=("Outfit", 18, "bold"), bg="#f8fafc", fg=color).pack(anchor="w")

            # 3. Instruction
            tk.Label(audit_win, text="Double-click any completed course to view detailed section analysis.", 
                     font=("Inter", 9, "italic"), bg='white', fg=COLORS['text_light']).pack(pady=(0, 10))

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
            tk.Label(footer, text=f"({count_taken} of {len(required)} grade-specific subjects recorded)", 
                     font=FONTS['small'], bg=COLORS['background']).pack()

            tk.Button(audit_win, text="🔍 VIEW SUBJECT DETAILS", command=lambda: on_double_click(None), 
                      bg=COLORS['primary'], fg='white', font=("Inter", 10, "bold"), width=30, bd=0, pady=12, cursor="hand2").pack(pady=10)
            tk.Button(audit_win, text="CLOSE TRANSCRIPT", command=audit_win.destroy, 
                      bg="#f1f5f9", fg=COLORS['text_light'], font=("Inter", 10, "bold"), width=30, bd=0, pady=12, cursor="hand2").pack(pady=5)

        except Exception as e:
            messagebox.showerror("Audit Error", f"Could not generate audit: {e}")
