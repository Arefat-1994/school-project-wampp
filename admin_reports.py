"""
Admin Reports Module
Displays statistics, charts, and allows exporting data.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS
from utils import execute_query, center_window, export_to_excel, export_to_pdf
import sys

# Try importing matplotlib
try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
except Exception:
    MATPLOTLIB_AVAILABLE = False

class AdminReports:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("School Reports & Analytics")
        self.window.geometry("1100x750")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 750)
        
        self.create_ui()
        
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="Comprehensive Reports & Analytics", bg=COLORS['primary'], fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Main Scrollable Area
        self.canvas = tk.Canvas(self.window, bg=COLORS['background'])
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['background'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Section 1: KPI Cards
        self.create_summary_cards()
        
        # Section 2: Charts
        self.create_charts_section()
        
        # Section 3: Export
        self.create_export_section()

    def create_summary_cards(self):
        cards_frame = tk.Frame(self.scrollable_frame, bg=COLORS['background'])
        cards_frame.pack(fill="x", padx=20, pady=20)
        
        try:
            total_students = execute_query("SELECT COUNT(*) FROM student_registrations", fetch=True, fetch_one=True)[0]
            total_teachers = execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True)[0]
            male_students = execute_query("SELECT COUNT(*) FROM student_registrations WHERE gender='Male'", fetch=True, fetch_one=True)[0]
            female_students = execute_query("SELECT COUNT(*) FROM student_registrations WHERE gender='Female'", fetch=True, fetch_one=True)[0]
        except:
            total_students = 0
            total_teachers = 0
            male_students = 0
            female_students = 0
        
        self.draw_card(cards_frame, "Total Students", total_students, COLORS.get('info', '#17a2b8'))
        self.draw_card(cards_frame, "Total Teachers", total_teachers, COLORS.get('success', '#28a745'))
        self.draw_card(cards_frame, "Male Students", male_students, COLORS.get('secondary', '#6c757d'))
        self.draw_card(cards_frame, "Female Students", female_students, COLORS.get('warning', '#ffc107'))

    def draw_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg=color, width=200, height=100)
        card.pack(side="left", padx=10, expand=True, fill='x')
        card.pack_propagate(False)
        
        tk.Label(card, text=title, bg=color, fg='white', font=("Helvetica", 12)).pack(pady=(20, 5))
        tk.Label(card, text=str(value), bg=color, fg='white', font=("Helvetica", 24, "bold")).pack()

    def create_charts_section(self):
        charts_frame = tk.Frame(self.scrollable_frame, bg=COLORS['background'])
        charts_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Grade Distribution Chart
        grade_frame = tk.LabelFrame(charts_frame, text="Students per Grade", bg=COLORS['background'], font=FONTS['bold'])
        grade_frame.pack(side="left", fill="both", expand=True, padx=10)
        
        self.draw_grade_chart(grade_frame)
        
    def draw_grade_chart(self, parent):
        try:
            data = execute_query("SELECT grade_level, COUNT(*) FROM student_registrations GROUP BY grade_level ORDER BY grade_level", fetch=True)
        except:
            data = []
            
        if not data:
            tk.Label(parent, text="No Data Available", bg=COLORS['background']).pack(pady=20)
            return

        grades = [d[0] for d in data]
        counts = [d[1] for d in data]

        if MATPLOTLIB_AVAILABLE:
            fig, ax = plt.subplots(figsize=(5, 4))
            ax.bar(grades, counts, color='skyblue')
            ax.set_ylabel("Count")
            ax.set_title("Student Enrollment by Grade")
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            # Simple Canvas Bar Chart Fallback
            c = tk.Canvas(parent, bg='white', height=300)
            c.pack(fill="both", expand=True, padx=10, pady=10)
            
            c.create_text(150, 150, text="Matplotlib not found.\nShowing simple data:\n" + "\n".join([f"{g}: {c}" for g, c in zip(grades, counts)]), font=("Helvetica", 12))

    def create_export_section(self):
        export_frame = tk.LabelFrame(self.scrollable_frame, text="Data Export", bg=COLORS['background'], font=FONTS['bold'])
        export_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(export_frame, text="📥 Export All Students (Excel)", command=self.export_students_excel, bg=COLORS['success'], fg='white', font=FONTS['bold']).pack(side="left", padx=20, pady=20)
        tk.Button(export_frame, text="Close", command=self.window.destroy, bg=COLORS['danger'], fg='white', width=15).pack(side="right", padx=20, pady=20)

    def export_students_excel(self):
        try:
            data = execute_query("SELECT * FROM student_registrations", fetch=True)
            if data:
                # Assuming first row is headers if we could fetch them, but usually fetch returns just data
                # Hardcoding common columns or fetching metadata would be better
                # For now, generic columns or just dumping data
                cols = ["ID", "Student ID", "First Name", "Last Name", "Gender", "DOB", "Class", "Section", "Year", "Semester", "Status", "Reg Date", "Email", "Phone", "Address", "City", "State", "Postal", "Father", "F. Phone", "Mother", "M. Phone", "Guardian", "G. Phone", "Prev School", "Grade Cert", "Updated"]
                # Adjust cols length to data length
                if len(data) > 0:
                    if len(data[0]) != len(cols):
                        cols = [f"Col_{i}" for i in range(len(data[0]))]
                
                export_to_excel(data, cols, "All_Students_Export")
            else:
                messagebox.showinfo("Info", "No data to export.")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
