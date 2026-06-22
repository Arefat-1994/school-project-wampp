"""
Student Profile - About Me / View Profile
"""

import tkinter as tk
from tkinter import ttk
from config import COLORS, FONTS
from utils import execute_query, center_window, load_image_for_display, format_date
import os

class StudentProfile:
    def __init__(self, user_id, student_id):
        self.user_id = user_id
        self.student_id = student_id
        
        self.window = tk.Toplevel()
        self.window.title("My Profile")
        self.window.geometry("900x700")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 900, 700)
        
        self.create_ui()
    
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="My Profile", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        # Main scroll content
        main_frame = tk.Frame(self.window, bg=COLORS['background'])
        main_frame.pack(fill="both", expand=True)
        
        self.canvas = tk.Canvas(main_frame, bg=COLORS['background'])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.canvas.yview)
        content = tk.Frame(self.canvas, bg=COLORS['background'])
        
        content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=content, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")

        # Mouse Wheel Support - Safe Hover Binding
        def _bind_mouse(e):
            self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
            self.canvas.bind_all("<Button-4>", self._on_mouse_wheel)
            self.canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        def _unbind_mouse(e):
            self.canvas.unbind_all("<MouseWheel>")
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")

        self.canvas.bind("<Enter>", _bind_mouse)
        self.canvas.bind("<Leave>", _unbind_mouse)
        
        # Load application data with specific columns matching table order
        # Table: student_photo_path(30), father_photo_path(31), mother_photo_path(32), 
        #        student_id_path(33), grade_certificate_path(34), selected_grade(35)
        query = """
            SELECT first_name, last_name, date_of_birth, gender, nationality, email, phone,
                   address, city, state, postal_code,
                   father_name, father_occupation, father_phone, father_email,
                   mother_name, mother_occupation, mother_phone, mother_email,
                   guardian_name, guardian_relation, guardian_phone, guardian_email,
                   student_photo_path, student_id, application_status, selected_grade
            FROM applications 
            WHERE user_id=%s 
            ORDER BY id DESC LIMIT 1
        """
        app = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
        
        if not app:
            tk.Label(content, text="No application found. Please fill out the application form first.", 
                    bg=COLORS['background'], font=FONTS['subheader'], fg=COLORS['danger']).pack(pady=50)
            return

        # Extract data with proper indices based on SELECT order
        first_name = app[0] or ""
        last_name = app[1] or ""
        dob = app[2]
        gender = app[3] or ""
        nationality = app[4] or ""
        email = app[5] or ""
        phone = app[6] or ""
        address = app[7] or ""
        city = app[8] or ""
        state = app[9] or ""
        postal_code = app[10] or ""
        father_name = app[11] or ""
        mother_name = app[15] or ""
        guardian_name = app[19] or ""
        photo_path = app[23]  # student_photo_path
        student_id = app[24] or ""  # student_id
        status = app[25] or "Pending"  # application_status
        selected_grade = app[26] or ""  # selected_grade

        # ===== Top Profile Section =====
        top_frame = tk.Frame(content, bg=COLORS['white'], relief="raised", borderwidth=1)
        top_frame.pack(fill="x", pady=10, padx=10)
        
        # Profile picture
        pic_frame = tk.Frame(top_frame, bg=COLORS['white'])
        pic_frame.pack(side="left", padx=20, pady=20)
        
        profile_pic = None
        if photo_path and os.path.exists(photo_path):
            profile_pic = load_image_for_display(photo_path, (150, 150))
        
        if profile_pic:
            pic_label = tk.Label(pic_frame, image=profile_pic, bg=COLORS['white'])
            pic_label.image = profile_pic
            pic_label.pack()
        else:
            tk.Label(pic_frame, text="No Photo", bg=COLORS['secondary'], fg=COLORS['white'],
                    font=FONTS['normal'], width=15, height=7).pack()
        
        # Basic info beside photo
        info_frame = tk.Frame(top_frame, bg=COLORS['white'])
        info_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(info_frame, text=f"{first_name} {last_name}", bg=COLORS['white'], 
                fg=COLORS['primary'], font=FONTS['header']).pack(anchor="w")
        tk.Label(info_frame, text=f"Student ID: {student_id}", bg=COLORS['white'], 
                font=FONTS['bold']).pack(anchor="w", pady=2)
        if selected_grade:
            tk.Label(info_frame, text=f"Grade: {selected_grade}", bg=COLORS['white'], 
                    font=FONTS['normal']).pack(anchor="w", pady=2)
        tk.Label(info_frame, text=f"Status: {status}", bg=COLORS['white'], 
                fg=COLORS['success'] if status == 'Approved' else COLORS['warning'],
                font=FONTS['bold']).pack(anchor="w", pady=2)
        
        # ===== Personal Information Section =====
        personal_section = tk.LabelFrame(content, text="Personal Information", 
                                         bg=COLORS['background'], font=FONTS['subheader'], fg=COLORS['primary'])
        personal_section.pack(fill="x", padx=10, pady=10)
        
        info_grid = tk.Frame(personal_section, bg=COLORS['background'])
        info_grid.pack(fill="x", padx=10, pady=10)
        
        self.add_info_row(info_grid, 0, "Full Name:", f"{first_name} {last_name}")
        self.add_info_row(info_grid, 1, "Date of Birth:", format_date(dob) if dob else "Not provided")
        self.add_info_row(info_grid, 2, "Gender:", gender)
        self.add_info_row(info_grid, 3, "Nationality:", nationality)
        self.add_info_row(info_grid, 4, "Email:", email)
        self.add_info_row(info_grid, 5, "Phone:", phone)
        self.add_info_row(info_grid, 6, "Address:", f"{address}, {city}, {state} {postal_code}".strip(", "))
        
        # ===== Parent/Guardian Information Section =====
        parent_section = tk.LabelFrame(content, text="Parent/Guardian Information", 
                                       bg=COLORS['background'], font=FONTS['subheader'], fg=COLORS['primary'])
        parent_section.pack(fill="x", padx=10, pady=10)
        
        parent_grid = tk.Frame(parent_section, bg=COLORS['background'])
        parent_grid.pack(fill="x", padx=10, pady=10)
        
        self.add_info_row(parent_grid, 0, "Father's Name:", father_name)
        self.add_info_row(parent_grid, 1, "Mother's Name:", mother_name)
        if guardian_name:
            self.add_info_row(parent_grid, 2, "Guardian's Name:", guardian_name)
    
    def add_info_row(self, parent, row, label, value):
        """Helper to add a label-value pair to a grid"""
        tk.Label(parent, text=label, bg=COLORS['background'], font=FONTS['bold'], 
                anchor="w", width=15).grid(row=row, column=0, sticky="w", pady=3)
        tk.Label(parent, text=value or "Not provided", bg=COLORS['background'], 
                font=FONTS['normal'], anchor="w").grid(row=row, column=1, sticky="w", pady=3, padx=10)

    def _on_mouse_wheel(self, event):
        """Handle mouse wheel scrolling"""
        try:
            if not self.canvas.winfo_exists(): return
            if event.num == 4: # Linux scroll up
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5: # Linux scroll down
                self.canvas.yview_scroll(1, "units")
            else: # Windows/Mac
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass

