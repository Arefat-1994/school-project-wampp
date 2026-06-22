"""Teacher Courses - View Assigned Courses"""
import tkinter as tk
from tkinter import ttk
from config import COLORS, FONTS
from utils import execute_query, center_window

class TeacherCourses:
    def __init__(self, user_id, teacher_id):
        self.user_id = user_id
        self.teacher_id = teacher_id
        
        self.window = tk.Toplevel()
        self.window.title("My Courses")
        self.window.geometry("800x500")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 800, 500)
        
        self.create_ui()
    
    def create_ui(self):
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="My Assigned Courses", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        columns = ("Code", "Name", "Department", "Credits", "Year", "Semester", "Academic Year", "Students")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 200 if col == "Name" else 100
            self.tree.column(col, width=width, anchor="center")
        
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=20)
        scrollbar.pack(side="right", fill="y", pady=20, padx=(0, 20))
        
        self.load_courses()
    
    def load_courses(self):
        query = """
            SELECT grade_level, subject_name, academic_year, semester
            FROM teacher_assignments
            WHERE teacher_id = %s AND is_active = TRUE
            ORDER BY academic_year DESC, semester DESC
        """
        courses = execute_query(query, (self.teacher_id,), fetch=True)
        
        if courses:
            for course in courses:
                # Add placeholders for credits and student count if needed, or just show what we have
                # Tree has ("Code", "Name", "Department", "Credits", "Year", "Semester", "Academic Year", "Students")
                # Let's simplify the tree if columns don't match our new assignment structure
                display_vals = (course[0], course[1], "-", "-", "-", course[3], course[2], "-")
                self.tree.insert("", "end", values=display_vals)
