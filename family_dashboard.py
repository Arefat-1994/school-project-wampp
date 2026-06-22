"""
Family Dashboard - View Student Progress and Results
Modern, sidebar-based layout for guardians
"""
import tkinter as tk
from tkinter import ttk, messagebox
import re
from config import COLORS, FONTS, WINDOW_SIZES, ACADEMIC_YEAR
from utils import center_window, execute_query
import sys
from family_progress import FamilyProgress, FamilyResults # Import correctly at top level

class FamilyDashboard:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.family_id = None
        self.linked_students = []
        self.current_window = None # Keep reference to child windows
        
        self.load_family_info()
        
        self.window = tk.Tk()
        self.window.title(f"LMS - Family Portal ({self.username})")
        self.window.geometry(WINDOW_SIZES['dashboard'])
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 750)
        
        self.create_ui()
        self.window.mainloop()
    
    def load_family_info(self):
        query = "SELECT id, guardian_name, guardian_phone, locked_at FROM families WHERE user_id = %s"
        family = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
        
        self.is_locked = False
        if family:
            self.family_id = family[0]
            guardian_name = family[1]
            guardian_phone = family[2]
            if len(family) > 3 and family[3]: self.is_locked = True
            
            if guardian_name and guardian_phone:
                clean_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(guardian_phone))
                # Improved query: Priority to student_registrations (officially registered)
                # then students table, then applications (for pending/drafts)
                student_query = """
                    SELECT 
                        COALESCE(sr.registration_id, s.id, a.id) as id,
                        COALESCE(sr.student_id, s.student_id, a.student_id) as student_id,
                        COALESCE(sr.first_name, s.first_name, a.first_name),
                        COALESCE(sr.last_name, s.last_name, a.last_name),
                        COALESCE(sr.grade_level, a.selected_grade, 'Grade 1') as grade_level,
                        a.guardian_name,
                        a.guardian_relation
                    FROM applications a
                    LEFT JOIN students s ON a.student_id = s.student_id OR a.id = s.user_id # Fuzzy link fallback
                    LEFT JOIN student_registrations sr ON a.student_id = sr.student_id
                    WHERE (LOWER(TRIM(a.guardian_name)) = LOWER(TRIM(%s)) OR LOWER(TRIM(a.father_name)) = LOWER(TRIM(%s)) OR LOWER(TRIM(a.mother_name)) = LOWER(TRIM(%s)))
                    AND (REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(a.guardian_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(a.father_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(a.mother_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(a.phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s)
                    GROUP BY a.id
                """
                params = (guardian_name, guardian_name, guardian_name, clean_phone, clean_phone, clean_phone, clean_phone)
                self.linked_students = execute_query(student_query, params, fetch=True) or []
    
    def create_ui(self):
        """Create premium family dashboard UI"""
        # --- SIDEBAR ---
        sidebar = tk.Frame(self.window, bg=COLORS['primary'], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo_frame = tk.Frame(sidebar, bg=COLORS['primary'], pady=40)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="GRADEMASTER", bg=COLORS['primary'], fg=COLORS['white'], font=("Outfit", 24, "bold")).pack()
        tk.Label(logo_frame, text="FAMILY PORTAL", bg=COLORS['primary'], fg=COLORS['info'], font=("Inter", 10, "bold")).pack()

        nav_container = tk.Frame(sidebar, bg=COLORS['primary'], pady=10)
        nav_container.pack(fill="both", expand=True)

        nav_items = [
            ("🏠", "Home Dashboard", None),
            ("🚀", "Submit Application", self.open_submission if not self.is_locked else None),
            ("📈", "Student Progress", self.open_progress),
            ("📊", "Academic Results", self.open_results),
            ("📅", "Meetings & Events", self.open_meetings),
            ("💬", "Messages", self.open_messages),
            ("👪", "Family Profile", self.open_profile),
        ]

        for icon, text, cmd in nav_items:
            if text == "🚀 Submit Application" and self.is_locked: continue
            btn = tk.Button(nav_container, text=f"  {icon}   {text}", bg=COLORS['primary'], fg=COLORS['white'],
                           font=("Inter", 11), bd=0, anchor="w", padx=30, pady=15, 
                           activebackground=COLORS['accent'], activeforeground=COLORS['white'],
                           cursor="hand2", command=cmd if cmd else lambda: None)
            btn.pack(fill="x")

        tk.Label(sidebar, text="© 2026 WAMPP", bg=COLORS['primary'], fg=COLORS['text_light'],
                 font=("Inter", 8)).pack(side="bottom", pady=20)

        # --- MAIN CONTENT ---
        main_content = tk.Frame(self.window, bg=COLORS['background'])
        main_content.pack(side="right", fill="both", expand=True)

        top_bar = tk.Frame(main_content, bg=COLORS['white'], height=70)
        top_bar.pack(fill="x")
        tk.Label(top_bar, text=f"Welcome, {self.username}", bg=COLORS['white'], fg=COLORS['text_dark'], font=FONTS['subheader']).pack(side="left", padx=30, pady=20)

        # Logout Button in Header
        tk.Button(top_bar, text="⏻ Sign Out", bg=COLORS['danger'], fg='white', font=("Inter", 10, "bold"),
                 command=self.logout, padx=15, pady=5).pack(side="right", padx=30)

        
        if self.is_locked:
            tk.Label(top_bar, text="✅ Profile Verified", bg=COLORS['white'], fg=COLORS['success'], font=FONTS['bold']).pack(side="right", padx=30)

        # Dynamic area
        self.scroll_canvas = tk.Canvas(main_content, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_content, orient="vertical", command=self.scroll_canvas.yview)
        scrollable_frame = tk.Frame(self.scroll_canvas, bg=COLORS['background'])

        scrollable_frame.bind("<Configure>", lambda e: self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all")))
        self.scroll_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=920)
        self.scroll_canvas.configure(yscrollcommand=scrollbar.set)
        self.scroll_canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y")

        # Mouse Wheel Support with Hover
        def _bind_mousewheel(event):
            self.scroll_canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
            self.scroll_canvas.bind_all("<Button-4>", self._on_mouse_wheel)
            self.scroll_canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        def _unbind_mousewheel(event):
            self.scroll_canvas.unbind_all("<MouseWheel>")
            self.scroll_canvas.unbind_all("<Button-4>")
            self.scroll_canvas.unbind_all("<Button-5>")

        self.scroll_canvas.bind('<Enter>', _bind_mousewheel)
        self.scroll_canvas.bind('<Leave>', _unbind_mousewheel)

        # Linked Students List
        tk.Label(scrollable_frame, text="My Linked Students", font=FONTS['subheader'], bg=COLORS['background'], fg=COLORS['text_dark']).pack(anchor="w", padx=10, pady=(0, 20))

        if self.linked_students:
            for s in self.linked_students:
                card = tk.Frame(scrollable_frame, bg=COLORS['white'], pady=20, padx=20)
                card.pack(fill="x", pady=10, padx=10)
                
                info = tk.Frame(card, bg=COLORS['white'])
                info.pack(side="left")
                tk.Label(info, text=f"{s[2]} {s[3]}", font=("Inter", 14, "bold"), bg=COLORS['white'], fg=COLORS['primary']).pack(anchor="w")
                tk.Label(info, text=f"Grade: {s[4]} | Student ID: {s[1]}", bg=COLORS['white'], font=FONTS['normal']).pack(anchor="w", pady=2)
                
                actions = tk.Frame(card, bg=COLORS['white'])
                actions.pack(side="right")
                tk.Button(actions, text="Progress", bg=COLORS['info'], fg='white', font=FONTS['small'], width=10, command=lambda st=s: self.view_student_progress(st)).pack(side="left", padx=5)
                tk.Button(actions, text="Results", bg=COLORS['success'], fg='white', font=FONTS['small'], width=10, command=lambda st=s: self.view_student_results(st)).pack(side="left", padx=5)
        else:
            tk.Label(scrollable_frame, text="No students linked. Ensure your phone matches the application records.", bg=COLORS['background'], fg=COLORS['text_light'], pady=40).pack()

        # Notice Board
        tk.Label(scrollable_frame, text="Parent Portal Announcements", font=FONTS['subheader'], bg=COLORS['background'], fg=COLORS['text_dark'], pady=25).pack(anchor="w", padx=10)
        ann_container = tk.Frame(scrollable_frame, bg=COLORS['background'])
        ann_container.pack(fill="x", padx=10)
        self.load_announcements_ui(ann_container)

    def load_announcements_ui(self, parent):
        query = "SELECT title, content, created_at FROM announcements WHERE (target_role = 'family' OR target_role = 'All') AND is_active = TRUE ORDER BY created_at DESC LIMIT 3"
        announcements = execute_query(query, fetch=True)
        if announcements:
            for title, content, created_at in announcements:
                f = tk.Frame(parent, bg=COLORS['white'], pady=15, padx=20)
                f.pack(fill="x", pady=5)
                tk.Label(f, text=title, bg=COLORS['white'], font=FONTS['bold'], fg=COLORS['primary']).pack(anchor="w")
                tk.Label(f, text=content[:150] + "...", bg=COLORS['white'], font=FONTS['normal'], wraplength=800, justify="left").pack(anchor="w", pady=5)
        else:
            tk.Label(parent, text="No new updates for parents.", bg=COLORS['background'], fg=COLORS['text_light']).pack(pady=20)

    def view_student_progress(self, student):
        if not self.family_id:
            messagebox.showwarning("Incomplete Profile", "Please complete your family profile first.")
            return
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = FamilyProgress(self.user_id, self.family_id, [student])

    def view_student_results(self, student):
        if not self.family_id:
            messagebox.showwarning("Incomplete Profile", "Please complete your family profile first.")
            return
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = FamilyResults(self.user_id, self.family_id, [student])
    
    def open_progress(self):
        if not self.linked_students:
            messagebox.showinfo("No Students", "No students are currently linked to your profile.")
            return
        if not self.family_id:
            messagebox.showwarning("Incomplete Profile", "Please complete your family profile first.")
            return
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = FamilyProgress(self.user_id, self.family_id, self.linked_students)
    
    def open_results(self):
        if not self.linked_students:
            messagebox.showinfo("No Students", "No students are currently linked to your profile.")
            return
        if not self.family_id:
            messagebox.showwarning("Incomplete Profile", "Please complete your family profile first.")
            return
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        # Use FamilyResults imported from family_progress
        self.current_window = FamilyResults(self.user_id, self.family_id, self.linked_students)
    
    def open_meetings(self):
        from family_meetings import FamilyMeetings
        FamilyMeetings(self.user_id, self.family_id)
    
    def open_messages(self):
        from student_messages import StudentMessages
        StudentMessages(self.user_id, self.username)

    def open_profile(self):
        from family_profile import FamilyProfile
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = FamilyProfile(self.user_id, self.family_id)
        # We don't refresh immediately because Profile is a separate window. 
        # Refreshing destroys the main dashboard while Profile is open? No, it rebuilds widgets.
        # But if we refresh, we lose the 'current_window' reference if we are not careful?
        # Actually refresh_dashboard calls create_ui which re-binds things.
        # We should refresh ONLY when Profile CLOSES if logic dictates.
        # But the original code refreshed immediately. Let's keep it but verify it doesn't break refs.
        # self.refresh_dashboard() # Removed as per instruction

    def open_submission(self):
        if self.is_locked:
            messagebox.showinfo("Locked", "Your application is already locked.")
            return
        from family_submission import FamilySubmission
        if self.current_window: 
            try: self.current_window.window.destroy()
            except: pass
        self.current_window = FamilySubmission(self.user_id, self.family_id)
        # self.refresh_dashboard() # Removed as per instruction

    def refresh_dashboard(self):
        self.load_family_info()
        for widget in self.window.winfo_children(): widget.destroy()
        self.create_ui()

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
