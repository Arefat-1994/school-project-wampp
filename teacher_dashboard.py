"""
Teacher Dashboard - Main Interface
Modern, sidebar-based layout for class management
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, WINDOW_SIZES
from utils import center_window, execute_query, load_image_for_display
import sys
import os

class TeacherDashboard:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.teacher_id = None
        self.teacher_info = {}
        
        self.load_teacher_info()
        
        self.window = tk.Tk()
        self.window.title(f"LMS - Teacher Portal ({self.username})")
        self.window.geometry(WINDOW_SIZES['dashboard'])
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 750)
        
        self.create_ui()
        self.window.mainloop()
    
    def load_teacher_info(self):
        # Fetch detailed info explicitly
        query = """
            SELECT t.id, t.teacher_id, t.first_name, t.last_name, t.email, t.phone, 
                   t.role, t.profile_picture, t.status,
                   GROUP_CONCAT(DISTINCT tc.grade_level SEPARATOR ', ') as grades,
                   GROUP_CONCAT(DISTINCT tc.subject_name SEPARATOR ', ') as subjects
            FROM teachers t
            LEFT JOIN teacher_assignments tc ON t.id = tc.teacher_id
            WHERE t.user_id = %s
            GROUP BY t.id
        """
        result = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
        
        if result:
            self.teacher_id = result[0]
            self.teacher_info = {
                "id": result[0],
                "teacher_id": result[1],
                "first_name": result[2],
                "last_name": result[3],
                "email": result[4],
                "phone": result[5],
                "role": result[6],
                "profile_picture": result[7],
                "status": result[8],
                "grade": result[9],
                "subject": result[10]
            }
    
    def create_ui(self):
        """Create premium teacher dashboard UI"""
        # --- SIDEBAR ---
        sidebar = tk.Frame(self.window, bg=COLORS['primary'], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Profile Section in Sidebar
        profile_area = tk.Frame(sidebar, bg=COLORS['primary'], pady=40)
        profile_area.pack(fill="x")

        # Circular-like Image frame
        if self.teacher_info and self.teacher_info.get('profile_picture'):
            img = load_image_for_display(self.teacher_info['profile_picture'], (120, 120))
            if img:
                lbl = tk.Label(profile_area, image=img, bg=COLORS['primary'])
                lbl.image = img
                lbl.pack()
        else:
            tk.Label(profile_area, text="👤", font=("Outfit", 48), bg=COLORS['primary'], fg=COLORS['white']).pack()

        tk.Label(profile_area, text=f"{self.teacher_info.get('first_name', '')} {self.teacher_info.get('last_name', '')}", 
                 bg=COLORS['primary'], fg=COLORS['white'], font=("Outfit", 16, "bold"), pady=10).pack()
        
        # Navigation
        nav_container = tk.Frame(sidebar, bg=COLORS['primary'], pady=10)
        nav_container.pack(fill="both", expand=True)

        nav_items = [
            ("📊", "Update Results", self.open_insert_results),
            ("🔍", "View Performance", self.open_view_results),
            ("📔", "My Assigned Courses", self.open_my_courses),
            ("💬", "Inbox & Messages", self.open_messages),
        ]

        for icon, text, cmd in nav_items:
            btn = tk.Button(nav_container, text=f"  {icon}   {text}", bg=COLORS['primary'], fg=COLORS['white'],
                           font=("Inter", 11), bd=0, anchor="w", padx=30, pady=15, 
                           activebackground=COLORS['accent'], activeforeground=COLORS['white'],
                           cursor="hand2", command=cmd)
            btn.pack(fill="x")

        # Sidebar Footer
        tk.Label(sidebar, text="© 2026 WAMPP", bg=COLORS['primary'], fg=COLORS['text_light'],
                 font=("Inter", 8)).pack(side="bottom", pady=20)

        # --- MAIN CONTENT ---
        main_content = tk.Frame(self.window, bg=COLORS['background'])
        main_content.pack(side="right", fill="both", expand=True)

        # Header bar
        top_bar = tk.Frame(main_content, bg=COLORS['white'], height=70)
        top_bar.pack(fill="x")
        
        tk.Label(top_bar, text="Faculty Dashboard", bg=COLORS['white'], fg=COLORS['text_dark'],
                 font=FONTS['subheader']).pack(side="left", padx=30, pady=20)

        # Logout Button in Header
        tk.Button(top_bar, text="⏻ Sign Out", bg=COLORS['danger'], fg='white', font=("Inter", 10, "bold"),
                 command=self.logout, padx=15, pady=5).pack(side="right", padx=30)

        
        status_tag = self.teacher_info.get('status', 'Active')
        tk.Label(top_bar, text=f"Status: {status_tag}", bg=COLORS['white'], fg=COLORS['success'] if status_tag == 'Active' else COLORS['warning'],
                 font=FONTS['bold']).pack(side="right", padx=30)

        # Dynamic Content
        self.scroll_canvas = tk.Canvas(main_content, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_content, orient="vertical", command=self.scroll_canvas.yview)
        scrollable_frame = tk.Frame(self.scroll_canvas, bg=COLORS['background'])

        scrollable_frame.bind("<Configure>", lambda e: self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all")))
        self.scroll_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=920)
        self.scroll_canvas.configure(yscrollcommand=scrollbar.set)

        self.scroll_canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y")

        # Mouse Wheel Support - Safe Hover Binding
        def _bind_mouse(e):
            self.scroll_canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
            self.scroll_canvas.bind_all("<Button-4>", self._on_mouse_wheel)
            self.scroll_canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        def _unbind_mouse(e):
            self.scroll_canvas.unbind_all("<MouseWheel>")
            self.scroll_canvas.unbind_all("<Button-4>")
            self.scroll_canvas.unbind_all("<Button-5>")

        self.scroll_canvas.bind("<Enter>", _bind_mouse)
        self.scroll_canvas.bind("<Leave>", _unbind_mouse)

        # Quick Stats / Course Grid
        tk.Label(scrollable_frame, text="Current Assignments", font=FONTS['subheader'], 
                 bg=COLORS['background'], fg=COLORS['text_dark']).pack(anchor="w", padx=10, pady=(0, 20))

        courses_container = tk.Frame(scrollable_frame, bg=COLORS['background'])
        courses_container.pack(fill="x")
        self.load_my_courses(courses_container)

        # Notice Board
        ann_label = tk.Label(scrollable_frame, text="Institutional Notices", font=FONTS['subheader'], 
                           bg=COLORS['background'], fg=COLORS['text_dark'], pady=25)
        ann_label.pack(anchor="w", padx=10)

        ann_container = tk.Frame(scrollable_frame, bg=COLORS['background'])
        ann_container.pack(fill="x", padx=10)
        self.load_announcements_ui(ann_container)

    def load_announcements_ui(self, parent):
        """Load Institution announcements"""
        query = """
            SELECT title, content, created_at FROM announcements 
            WHERE (target_role = 'teacher' OR target_role = 'All') AND is_active = TRUE 
            ORDER BY created_at DESC LIMIT 3
        """
        announcements = execute_query(query, fetch=True)
        if announcements:
            for title, content, created_at in announcements:
                f = tk.Frame(parent, bg=COLORS['white'], pady=15, padx=20)
                f.pack(fill="x", pady=5)
                tk.Label(f, text=title, bg=COLORS['white'], font=FONTS['bold'], fg=COLORS['primary']).pack(anchor="w")
                tk.Label(f, text=content[:150] + "..." if len(content) > 150 else content,
                         bg=COLORS['white'], font=FONTS['normal'], wraplength=800, justify="left").pack(anchor="w", pady=5)
        else:
            tk.Label(parent, text="No active announcements.", bg=COLORS['background'], fg=COLORS['text_light']).pack(pady=20)

    def load_my_courses(self, parent):
        if not self.teacher_id: return
        query = "SELECT grade_level, subject_name, semester FROM teacher_assignments WHERE teacher_id = %s AND is_active = TRUE"
        courses = execute_query(query, (self.teacher_id,), fetch=True)
        
        if courses:
            # Use dynamic grid
            row, col = 0, 0
            for c in courses:
                card = tk.Frame(parent, bg=COLORS['white'], padx=20, pady=20)
                card.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
                
                tk.Label(card, text=c[1], font=FONTS['bold'], bg=COLORS['white'], fg=COLORS['primary']).pack(anchor="w")
                tk.Label(card, text=f"Grade: {c[0]}", bg=COLORS['white'], font=FONTS['normal']).pack(anchor="w", pady=(5, 0))
                tk.Label(card, text=f"Semester: {c[2]}", bg=COLORS['white'], font=FONTS['small'], fg=COLORS['text_light']).pack(anchor="w")
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1
            for i in range(3): parent.columnconfigure(i, weight=1)
        else:
            tk.Label(parent, text="You have no active course assignments.", bg=COLORS['background'], fg=COLORS['text_light']).pack(pady=20)

    def open_insert_results(self):
        from teacher_results import TeacherResults
        TeacherResults(self.user_id, self.teacher_id, mode='insert')
    
    def open_view_results(self):
        from teacher_results import TeacherResults
        TeacherResults(self.user_id, self.teacher_id, mode='view')
    
    def open_my_courses(self):
        from teacher_courses import TeacherCourses
        TeacherCourses(self.user_id, self.teacher_id)
    
    def open_messages(self):
        from teacher_messages import TeacherMessages
        TeacherMessages(self.user_id, self.username)
    
    def logout(self):
        if messagebox.askyesno("Logout Session", "Are you sure you want to end your session?"):
            self.window.destroy()
            import subprocess
            subprocess.Popen([sys.executable, "main.py"])

    def _on_mouse_wheel(self, event):
        """Handle mouse wheel scrolling"""
        try:
            if not hasattr(self, 'scroll_canvas') or not self.scroll_canvas.winfo_exists():
                return
            if event.num == 4: # Linux scroll up
                self.scroll_canvas.yview_scroll(-1, "units")
            elif event.num == 5: # Linux scroll down
                self.scroll_canvas.yview_scroll(1, "units")
            else: # Windows/Mac
                self.scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass
