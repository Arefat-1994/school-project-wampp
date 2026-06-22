"""Admin Dashboard - Complete System Management"""
import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, WINDOW_SIZES
from utils import center_window, execute_query
import sys

class AdminDashboard:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        
        self.window = tk.Tk()
        self.window.title(f"Admin Dashboard - {self.username}")
        self.window.geometry(WINDOW_SIZES['dashboard'])
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 700)
        
        self.create_ui()
        self.window.mainloop()
    
    def create_ui(self):
        header = tk.Frame(self.window, bg=COLORS['primary'], height=80)
        header.pack(fill="x")
        
        tk.Label(header, text="Admin Dashboard", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=30, pady=20)
        
        tk.Label(header, text=f"Welcome, {self.username}!", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['subheader']).pack(side="left", padx=20)
        
        logout_btn = tk.Button(header, text="Logout", bg=COLORS['danger'], fg=COLORS['white'], 
                              font=FONTS['bold'], command=self.logout, cursor="hand2", width=10)
        logout_btn.pack(side="right", padx=30, pady=20)
        
        content = tk.Frame(self.window, bg=COLORS['background'])
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        nav_frame = tk.LabelFrame(content, text="Navigation", bg=COLORS['background'], 
                                 font=FONTS['subheader'], fg=COLORS['text_dark'])
        nav_frame.pack(side="left", fill="y", padx=(0, 20))
        
        nav_buttons = [
            ("Manage Students", self.open_students),
            ("Manage Teachers", self.open_teachers),
            ("Manage Courses", self.open_courses),
            ("View Results", self.open_results), # New Button
            ("View Applications", self.open_applications),
            ("Messages", self.open_messages),
            ("Announcements", self.open_announcements),
            ("Reports", self.open_reports),
        ]
        
        for text, command in nav_buttons:
            btn = tk.Button(nav_frame, text=text, bg=COLORS['primary'], fg=COLORS['white'], 
                          font=FONTS['normal'], command=command, cursor="hand2", width=25, height=2)
            btn.pack(pady=8, padx=15)
        
        info_frame = tk.LabelFrame(content, text="System Overview", bg=COLORS['background'], 
                                  font=FONTS['subheader'], fg=COLORS['text_dark'])
        info_frame.pack(side="left", fill="both", expand=True)
        
        self.load_statistics(info_frame)
    
    def load_statistics(self, parent):
        # Header for the info area
        tk.Label(parent, text="System Management & Insights", font=("Segoe UI", 16, "bold"), 
                 bg=COLORS['background'], fg=COLORS['primary']).pack(anchor="w", padx=20, pady=(10, 20))

        # --- SEMESTER CONTROL PANEL ---
        sem_frame = tk.LabelFrame(parent, text="🗓️ Registration Control", bg=COLORS['white'], 
                                 font=FONTS['bold'], padx=15, pady=10)
        sem_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Fetch current settings
        from config import ACADEMIC_YEAR
        settings = execute_query("SELECT semester, registration_status FROM registration_settings WHERE academic_year = %s", (ACADEMIC_YEAR,), fetch=True)
        status_dict = {str(s[0]): s[1] for s in settings} if settings else {}

        def toggle_registration(sem):
            current = status_dict.get(sem, 'CLOSED')
            new_status = 'OPEN' if current == 'CLOSED' else 'CLOSED'
            try:
                execute_query("""
                    INSERT INTO registration_settings (academic_year, semester, registration_status) 
                    VALUES (%s, %s, %s) 
                    ON DUPLICATE KEY UPDATE registration_status = %s
                """, (ACADEMIC_YEAR, sem, new_status, new_status))
                messagebox.showinfo("Success", f"Semester {sem} registration is now {new_status}")
                self.refresh_dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update registration: {e}")

        # Sem 1 Toggle
        s1_status = status_dict.get('1', 'CLOSED')
        s1_clr = COLORS['success'] if s1_status == 'OPEN' else COLORS['danger']
        f1 = tk.Frame(sem_frame, bg=COLORS['white'])
        f1.pack(side="left", expand=True)
        tk.Label(f1, text="Semester I:", bg=COLORS['white'], font=FONTS['normal']).pack(side="left")
        tk.Button(f1, text=s1_status, bg=s1_clr, fg='white', width=10, 
                  command=lambda: toggle_registration('1')).pack(side="left", padx=10)

        # Sem 2 Toggle
        s2_status = status_dict.get('2', 'CLOSED')
        s2_clr = COLORS['success'] if s2_status == 'OPEN' else COLORS['danger']
        f2 = tk.Frame(sem_frame, bg=COLORS['white'])
        f2.pack(side="left", expand=True)
        tk.Label(f2, text="Semester II:", bg=COLORS['white'], font=FONTS['normal']).pack(side="left")
        tk.Button(f2, text=s2_status, bg=s2_clr, fg='white', width=10, 
                  command=lambda: toggle_registration('2')).pack(side="left", padx=10)

        # --- ATTRACTIVE STATISTICS CARDS ---
        stats_container = tk.Frame(parent, bg=COLORS['background'])
        stats_container.pack(fill="x", padx=10)

        def create_stat_card(parent, label, value, color):
            card = tk.Frame(parent, bg='white', relief="solid", borderwidth=1, padx=15, pady=15)
            card.pack(side="left", expand=True, fill="both", padx=10)
            tk.Label(card, text=value, font=("Segoe UI", 24, "bold"), fg=color, bg='white').pack()
            tk.Label(card, text=label, font=("Segoe UI", 10), fg=COLORS['text_light'], bg='white').pack()

        student_count = execute_query("SELECT COUNT(*) FROM applications WHERE application_status='Approved'", fetch=True, fetch_one=True)[0]
        teacher_count = execute_query("SELECT COUNT(*) FROM teachers", fetch=True, fetch_one=True)[0]
        pending_apps = execute_query("SELECT COUNT(*) FROM applications WHERE application_status='Submitted'", fetch=True, fetch_one=True)[0]
        
        create_stat_card(stats_container, "Total Students", student_count, COLORS['primary'])
        create_stat_card(stats_container, "Total Teachers", teacher_count, COLORS['success'])
        create_stat_card(stats_container, "Pending Apps", pending_apps, COLORS['warning'])

        # Recent applications
        recent_frame = tk.LabelFrame(parent, text="🚀 Recent Activity", bg=COLORS['background'], font=FONTS['bold'])
        recent_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        query = """
            SELECT first_name, last_name, application_status, submitted_at, selected_grade
            FROM applications 
            ORDER BY submitted_at DESC
            LIMIT 5
        """
        applications = execute_query(query, fetch=True)
        
        if applications:
            for app in applications:
                frame = tk.Frame(recent_frame, bg=COLORS['white'], relief="flat", borderwidth=0)
                frame.pack(fill="x", padx=10, pady=5)
                
                # Striped effect
                lbl_txt = f" {app[0]} {app[1]} applied for {app[4]} "
                time_txt = app[3].strftime("%Y-%m-%d %H:%M") if app[3] else "Recently"
                
                tk.Label(frame, text=lbl_txt, bg='white', font=FONTS['normal']).pack(side="left", padx=5, pady=8)
                status_clr = COLORS['warning'] if app[2] == 'Submitted' else COLORS['success']
                tk.Label(frame, text=app[2], bg=status_clr, fg='white', font=FONTS['small'], width=12).pack(side="right", padx=15)
                tk.Label(frame, text=time_txt, bg='white', fg=COLORS['text_light'], font=FONTS['small']).pack(side="right", padx=10)
        else:
            tk.Label(recent_frame, text="No recent activity found.", bg=COLORS['background']).pack(padx=10, pady=10)

    def refresh_dashboard(self):
        """Re-render the statistics and activity section"""
        for widget in self.window.winfo_children():
            if widget.winfo_class() != 'Frame' or widget.winfo_name() != '!frame': # Keep header
                continue
        # Harder than expected because of layout. Simplified: destroy content frame children.
        # Let's find the content frame.
        for slave in self.window.pack_slaves():
             if isinstance(slave, tk.Frame) and slave.cget('bg') == COLORS['background']:
                  for inner in slave.pack_slaves():
                       if isinstance(inner, tk.LabelFrame) and inner.cget('text') == "System Overview":
                            # This is the old one. We need to clear it.
                            for w in inner.winfo_children(): w.destroy()
                            self.load_statistics(inner)
                            return
        # If not found, just restart UI
        for w in self.window.winfo_children(): w.destroy()
        self.create_ui()

    
    def open_students(self):
        from admin_students import AdminStudents
        AdminStudents(self.user_id)
    
    def open_teachers(self):
        from admin_teachers import AdminTeachers
        AdminTeachers(self.user_id)
    
    def open_courses(self):
        from admin_courses import AdminCourses
        AdminCourses(self.user_id)
    
    def open_applications(self):
        from admin_applications import AdminApplications
        AdminApplications(self.user_id)
    
    def open_messages(self):
        from admin_messages import AdminMessages
        AdminMessages(self.user_id, self.username)
    
    def open_announcements(self):
        from admin_announcements import AdminAnnouncements
        AdminAnnouncements(self.user_id)
    
    def open_reports(self):
        from admin_reports import AdminReports
        AdminReports(self.user_id)

    def open_results(self):
        from admin_results import AdminResults
        AdminResults(self.user_id)
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.window.destroy()
            import subprocess
            subprocess.Popen([sys.executable, "main.py"])
