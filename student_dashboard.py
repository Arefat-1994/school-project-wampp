"""
Student Dashboard - Main Interface
Navigation hub for all student functionalities
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, WINDOW_SIZES, ACADEMIC_YEAR
from utils import center_window, execute_query, get_cumulative_performance
import sys

class StudentDashboard:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.student_id = None
        self.student_info = None
        self.current_window = None # Manage child window references
        
        # Get student information
        self.load_student_info()
        
        # Create main window
        self.window = tk.Tk()
        self.window.title(f"{ACADEMIC_YEAR} - Student Portal")
        self.window.geometry(WINDOW_SIZES['dashboard'])
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 750)
        
        self.create_ui()
        self.window.mainloop()
    
    def load_student_info(self):
        """Load student and application information from database"""
        self.student_info = None # Full row for modules
        self.student_id = None
        self.student_rec = None  # Record from students table

        # 1. Fetch Application row with specific columns for stability
        # We still need a "fullish" row for some modules, so we'll select the standard ones
        app_q = """
            SELECT id, user_id, student_id, first_name, last_name, date_of_birth, gender, 
                   nationality, email, phone, address, city, state, postal_code,
                   father_name, mother_name, guardian_name, application_status, selected_grade
            FROM applications 
            WHERE user_id = %s 
            ORDER BY id DESC LIMIT 1
        """
        self.student_info = execute_query(app_q, (self.user_id,), fetch=True, fetch_one=True)
        
        # 2. Fetch student record status
        std_q = "SELECT id, user_id, student_id, first_name, last_name, status FROM students WHERE user_id = %s"
        self.student_rec = execute_query(std_q, (self.user_id,), fetch=True, fetch_one=True)

        if self.student_info:
            self.student_id = self.student_info[2] # student_id string (STU...)
            self.student_code = self.student_id
        elif self.student_rec:
            self.student_id = self.student_rec[2]
            self.student_code = self.student_id
    
    def create_ui(self):
        """Create the premium dashboard UI"""
        # --- SIDEBAR ---
        sidebar = tk.Frame(self.window, bg=COLORS['primary'], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # App Logo/Title
        logo_frame = tk.Frame(sidebar, bg=COLORS['primary'], pady=30)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="GRADEMASTER", bg=COLORS['primary'], fg=COLORS['white'], 
                 font=("Outfit", 24, "bold")).pack()
        tk.Label(logo_frame, text="STUDENT PORTAL", bg=COLORS['primary'], fg=COLORS['info'], 
                 font=("Inter", 10, "bold")).pack()

        # Navigation
        nav_container = tk.Frame(sidebar, bg=COLORS['primary'], pady=20)
        nav_container.pack(fill="both", expand=True)

        nav_items = [
            ("🏠", "Home Dashboard", None),
            ("📝", "Application Form", self.open_application),
            ("📚", "Course Registration", self.open_courses),
            ("📊", "Academic Results", self.open_results),
            ("💬", "Messages", self.open_messages),
            ("👤", "My Profile", self.open_profile),
        ]

        for icon, text, cmd in nav_items:
            btn = tk.Button(nav_container, text=f"  {icon}   {text}", bg=COLORS['primary'], fg=COLORS['white'],
                           font=("Inter", 11), bd=0, anchor="w", padx=30, pady=15, 
                           activebackground=COLORS['accent'], activeforeground=COLORS['white'],
                           cursor="hand2", command=cmd if cmd else lambda: None)
            btn.pack(fill="x")

        # Sidebar Footer
        tk.Label(sidebar, text="© 2026 WAMPP", bg=COLORS['primary'], fg=COLORS['text_light'],
                 font=("Inter", 8)).pack(side="bottom", pady=20)

        # --- MAIN CONTENT ---
        main_content = tk.Frame(self.window, bg=COLORS['background'])
        main_content.pack(side="right", fill="both", expand=True)

        # Top Bar
        top_bar = tk.Frame(main_content, bg=COLORS['white'], height=70)
        top_bar.pack(fill="x")
        
        welcome_text = f"Welcome back, {self.username}!"
        if self.student_rec:
            welcome_text = f"Greetings, {self.student_rec[3]}!" # student table first_name
        elif self.student_info:
            welcome_text = f"Greetings, {self.student_info[3]}!" # applications table first_name
        
        tk.Label(top_bar, text=welcome_text, bg=COLORS['white'], fg=COLORS['primary'],
                 font=("Outfit", 18, "bold")).pack(side="left", padx=30, pady=20)

        # Logout Button in Header
        tk.Button(top_bar, text="⏻ Sign Out", bg=COLORS['danger'], fg='white', font=("Inter", 10, "bold"),
                 command=self.logout, padx=15, pady=5).pack(side="right", padx=30)
        
        tk.Label(top_bar, text=f"Session: {ACADEMIC_YEAR}", bg=COLORS['white'], fg=COLORS['text_light'],
                 font=FONTS['small']).pack(side="right", padx=10)

        # Scrollable area
        self.canvas = tk.Canvas(main_content, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_content, orient="vertical", command=self.canvas.yview)
        scrollable_frame = tk.Frame(self.canvas, bg=COLORS['background'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=920)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y")

        # Mouse Wheel Support
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-4>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        # --- GRID CARDS ---
        cards_frame = tk.Frame(scrollable_frame, bg=COLORS['background'])
        cards_frame.pack(fill="x")

        # Student Info Bar (Added for "Perfect" UI)
        info_bar = tk.Frame(scrollable_frame, bg=COLORS['primary'], padx=20, pady=15)
        info_bar.pack(fill="x", padx=10, pady=(0, 10))
        
        display_id = self.student_id or "ID Pending"
        display_grade = (self.student_info[18] if self.student_info else "N/A")
        
        # NEW: Check Registration Window for Display (Robust check)
        reg_msg = "REGISTRATION: CLOSED"
        reg_msg_color = COLORS['danger']
        try:
            # Check for both 'I'/'II' and '1'/'2' formats for robustness
            reg_check = execute_query("SELECT registration_status FROM registration_settings WHERE academic_year = %s AND registration_status = 'OPEN'", (ACADEMIC_YEAR,), fetch=True)
            if reg_check:
                reg_msg = "REGISTRATION: OPEN"
                reg_msg_color = COLORS['success']
        except: pass

        tk.Label(info_bar, text=f"STUDENT ID: {display_id}", font=("Inter", 11, "bold"), 
                 bg=COLORS['primary'], fg=COLORS['info']).pack(side="left", padx=10)
        tk.Label(info_bar, text=" | ", font=("Inter", 11), bg=COLORS['primary'], fg=COLORS['white']).pack(side="left")
        tk.Label(info_bar, text=f"GRADE: {display_grade}", font=("Inter", 11, "bold"), 
                 bg=COLORS['primary'], fg=COLORS['white']).pack(side="left", padx=10)
        tk.Label(info_bar, text=f"   ● {reg_msg}", font=("Inter", 11, "bold"), 
                 bg=COLORS['primary'], fg=reg_msg_color).pack(side="right", padx=10)

        # 1. Profile Status Card
        status_card = tk.Frame(cards_frame, bg=COLORS['white'], padx=25, pady=25, relief="flat")
        status_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        tk.Label(status_card, text="Verification Status", font=FONTS['bold'], bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w")
        
        app_status = "Incomplete"
        app_color = COLORS['danger']
        current_grade = "N/A"

        if self.student_info:
            # Indices for SELECT * FROM applications:
            # ... Depends on schema, but typically:
            # id, user_id, student_id, first_name, last_name, dob, gender, nationality, email, phone, address, city, state, zip,
            # father_name, father_occ, father_phone, father_email, mother_name, mother_occ, mother_phone, mother_email,
            # guardian_name, guardian_rel, guardian_phone, guardian_email, photo, app_status(27?), grade(35?)
            
            # Using safer column-based logic if possible, but for cards we'll try to find them by index if known
            # or just show what we have.
            try:
                # Re-fetch specific status cols to be safe
                res = execute_query("SELECT application_status, selected_grade FROM applications WHERE user_id=%s ORDER BY id DESC LIMIT 1", (self.user_id,), fetch=True, fetch_one=True)
                if res:
                    app_status = res[0]
                    current_grade = res[1]
                    if app_status == 'Approved': app_color = COLORS['success']
                    elif app_status == 'Submitted': app_color = COLORS['info']
                    elif app_status == 'Draft': app_color = COLORS['secondary']
            except: pass

        tk.Label(status_card, text=app_status.upper(), font=("Inter", 20, "bold"), bg=COLORS['white'], fg=app_color).pack(anchor="w", pady=(10, 5))
        tk.Label(status_card, text=f"Grade Level: {current_grade}", font=FONTS['normal'], bg=COLORS['white'], fg=COLORS['text_dark']).pack(anchor="w")

        # 2. Promotion Eligibility Card
        promo_card = tk.Frame(cards_frame, bg=COLORS['white'], padx=25, pady=25)
        promo_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        tk.Label(promo_card, text="Academic Standing", font=FONTS['bold'], bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w")
        
        eligibility = {'eligible': False, 'average': 0, 'reason': 'No results'}
        if self.student_id:
            eligibility = get_cumulative_performance(self.student_id, ACADEMIC_YEAR)

        avg_text = f"{eligibility.get('average', 0)}%"
        promo_text = "Promotion Pending"
        p_color = COLORS['warning']

        if eligibility['eligible']:
            promo_text = "Promotional Eligible ✅"
            p_color = COLORS['success']
        else:
            promo_text = eligibility.get('reason', 'Promotion Pending')

        tk.Label(promo_card, text=avg_text, font=("Inter", 20, "bold"), bg=COLORS['white'], fg=COLORS['primary']).pack(anchor="w", pady=(10, 5))
        tk.Label(promo_card, text=promo_text, font=FONTS['bold'], bg=COLORS['white'], fg=p_color).pack(anchor="w")

        # 3. Registration Status Card
        reg_card = tk.Frame(cards_frame, bg=COLORS['white'], padx=25, pady=25)
        reg_card.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
        
        tk.Label(reg_card, text="Course Registration", font=FONTS['bold'], bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w")
        
        reg_status = "Not Enrolled"
        reg_color = COLORS['warning']
        reg_icon = "⭕"
        
        if self.student_id:
            try:
                # Robust ID matching
                clean_id = self.student_id.strip()
                alt_id = clean_id.replace("STU", "") if clean_id.startswith("STU") else clean_id

                # Optimized check: first check if ANY enrollment exists for this year
                q = "SELECT registration_status, semester FROM student_registrations WHERE (student_id=%s OR student_id=%s) AND academic_year=%s ORDER BY semester ASC"
                registrations = execute_query(q, (clean_id, alt_id, ACADEMIC_YEAR), fetch=True)
                
                if registrations:
                    # If multiple, show highest semester or combined
                    sem_list = [str(r[1]) for r in registrations]
                    # Map 1/2 to I/II for display consistency
                    sem_display = [("I" if s=="1" else ("II" if s=="2" else s)) for s in sem_list]
                    reg_status = "Enrolled"
                    if len(sem_display) > 1: reg_status = "Fully Enrolled"
                    else: reg_status = f"Enrolled (Sem {sem_display[0]})"
                    
                    reg_color = COLORS['success']
                    reg_icon = "✅"
                else:
                    # Check if they have ANY registration at all ever
                    any_reg_q = "SELECT academic_year, semester FROM student_registrations WHERE (student_id=%s OR student_id=%s) LIMIT 1"
                    any_reg = execute_query(any_reg_q, (clean_id, alt_id), fetch=True)
                    if any_reg:
                        reg_status = f"Enrolled ({any_reg[0][0]})"
                        reg_color = COLORS['info']
            except: pass

        tk.Label(reg_card, text=f"{reg_status} {reg_icon}", font=("Inter", 20, "bold"), bg=COLORS['white'], fg=reg_color).pack(anchor="w", pady=(10, 5))
        tk.Label(reg_card, text=f"Academic Year: {ACADEMIC_YEAR}", font=FONTS['small'], bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w")

        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)
        cards_frame.columnconfigure(2, weight=1)

        # Announcements Section (Premium List)
        ann_label = tk.Label(scrollable_frame, text="Recent Notice Board", font=FONTS['subheader'], 
                           bg=COLORS['background'], fg=COLORS['text_dark'], pady=15)
        ann_label.pack(anchor="w", padx=10)

        ann_container = tk.Frame(scrollable_frame, bg=COLORS['background'])
        ann_container.pack(fill="x", padx=10)
        self.load_announcements(ann_container)

    def load_announcements(self, parent):
        """Load and display recent announcements with premium styling"""
        query = """
            SELECT title, content, created_at 
            FROM announcements 
            WHERE (target_role = 'student' OR target_role = 'All') 
            AND is_active = TRUE 
            AND (start_date IS NULL OR start_date <= CURDATE())
            AND (end_date IS NULL OR end_date >= CURDATE())
            ORDER BY created_at DESC 
            LIMIT 5
        """
        announcements = execute_query(query, fetch=True)
        
        if announcements:
            for title, content, created_at in announcements:
                frame = tk.Frame(parent, bg=COLORS['white'], pady=15, padx=20)
                frame.pack(fill="x", pady=5)
                
                # Header with Date
                header = tk.Frame(frame, bg=COLORS['white'])
                header.pack(fill="x")
                
                tk.Label(header, text=title, bg=COLORS['white'], font=FONTS['bold'], fg=COLORS['primary']).pack(side="left")
                tk.Label(header, text=created_at.strftime("%b %d, %Y") if created_at else "", 
                         bg=COLORS['white'], font=FONTS['small'], fg=COLORS['text_light']).pack(side="right")
                
                tk.Label(frame, text=content[:200] + "..." if len(content) > 200 else content,
                         bg=COLORS['white'], font=FONTS['normal'], wraplength=800, justify="left").pack(anchor="w", pady=(5, 0))
        else:
            tk.Label(parent, text="You're all caught up! No new notices.", bg=COLORS['background'], 
                     font=FONTS['normal'], fg=COLORS['text_light']).pack(pady=40)

    def open_application(self):
        try:
            from student_application import StudentApplication
            if self.current_window: 
                try: self.current_window.window.destroy()
                except: pass
            self.current_window = StudentApplication(self.user_id, self.student_id)
            # Refresh when closed
            self.current_window.window.bind("<Destroy>", lambda e: self.window.after(100, self.refresh_dashboard))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open form: {e}")

    def open_courses(self):
        self.load_student_info() # Refresh data before opening
        if not self.student_id:
            messagebox.showwarning("Form Required", "Please fill out the application form first.")
            return
        
        # Explicit status check from DB
        status_res = execute_query("SELECT application_status FROM applications WHERE user_id=%s ORDER BY id DESC LIMIT 1", (self.user_id,), fetch=True, fetch_one=True)
        status = status_res[0] if status_res else 'Incomplete'
        
        if status != 'Approved':
            messagebox.showwarning("Status: Pending", f"Course registration is available after application approval. (Current Status: {status})")
            return
            
        from student_courses import StudentCourses
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = StudentCourses(self.user_id, self.student_info)
        # Refresh when closed
        self.current_window.window.bind("<Destroy>", lambda e: self.window.after(100, self.refresh_dashboard))

    def refresh_dashboard(self):
        """Reload data and refresh UI"""
        try:
            self.load_student_info()
            # Clear current UI and rebuild
            for widget in self.window.winfo_children():
                widget.destroy()
            self.create_ui()
        except: pass

    def open_results(self):
        self.load_student_info() # Refresh data before opening
        if not self.student_id:
            messagebox.showwarning("Form Required", "Please fill out the application form first.")
            return
            
        # Optional: check if approved for results too
        status_res = execute_query("SELECT application_status FROM applications WHERE user_id=%s ORDER BY id DESC LIMIT 1", (self.user_id,), fetch=True, fetch_one=True)
        status = status_res[0] if status_res else 'Incomplete'
        
        if status != 'Approved':
            messagebox.showwarning("Status: Pending", "Results are available after application approval.")
            return
            
        from student_results import StudentResults
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = StudentResults(self.user_id, self.student_id)

    def open_messages(self):
        from student_messages import StudentMessages
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = StudentMessages(self.user_id, self.username)

    def open_profile(self):
        self.load_student_info() # Refresh data before opening
        if not self.student_info:
            messagebox.showwarning("Incomplete Profile", "Please complete your application form first.")
            return
        from student_profile import StudentProfile
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = StudentProfile(self.user_id, self.student_id)

    def logout(self):
        if messagebox.askyesno("Logout Session", "Are you sure you want to end your session?"):
            self.window.destroy()

    def _on_mouse_wheel(self, event):
        """Handle mouse wheel scrolling"""
        if event.num == 4: # Linux scroll up
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5: # Linux scroll down
            self.canvas.yview_scroll(1, "units")
        else: # Windows/Mac
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
