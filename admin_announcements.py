"""
Admin Announcements Module
Manage system-wide announcements (Events, News, Meetings, etc.)
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkcalendar import DateEntry
from config import COLORS, FONTS
from utils import execute_query, center_window, get_user_by_id
from datetime import datetime

class AdminAnnouncements:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Manage Announcements")
        self.window.geometry("1000x800")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1000, 800)
        
        # Table creation is handled by fix_dashboard_tables.py, but good to ensure
        self.ensure_table_exists()
        self.create_ui()
        self.load_announcements()

    def ensure_table_exists(self):
        # We assume the table is created correctly by the fix script with new schema
        pass

    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="Announcements & Events", bg=COLORS['primary'], fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Main Content
        main_frame = tk.Frame(self.window, bg=COLORS['background'])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left Panel: Create Form
        left_panel = tk.LabelFrame(main_frame, text="Post New Announcement", bg=COLORS['background'], font=FONTS['bold'])
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(left_panel, text="Title:", bg=COLORS['background']).pack(anchor="w", padx=10, pady=5)
        self.title_entry = ttk.Entry(left_panel, width=40)
        self.title_entry.pack(fill="x", padx=10)
        
        # Target Role
        tk.Label(left_panel, text="Target Role:", bg=COLORS['background']).pack(anchor="w", padx=10, pady=5)
        self.role_cb = ttk.Combobox(left_panel, values=["All", "Student", "Teacher", "Family / Parent", "Admin"], state="readonly")
        self.role_cb.set("All")
        self.role_cb.pack(fill="x", padx=10)

        # Priority
        tk.Label(left_panel, text="Priority:", bg=COLORS['background']).pack(anchor="w", padx=10, pady=5)
        self.prio_cb = ttk.Combobox(left_panel, values=["Normal", "High", "Urgent"], state="readonly")
        self.prio_cb.set("Normal")
        self.prio_cb.pack(fill="x", padx=10)
        
        # Dates
        date_frame = tk.Frame(left_panel, bg=COLORS['background'])
        date_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(date_frame, text="Start Date:", bg=COLORS['background']).pack(side="left")
        self.start_date = DateEntry(date_frame, width=12, background=COLORS['primary'], foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.start_date.pack(side="left", padx=(5, 10))
        
        tk.Label(date_frame, text="End Date:", bg=COLORS['background']).pack(side="left")
        self.end_date = DateEntry(date_frame, width=12, background=COLORS['primary'], foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.end_date.pack(side="left", padx=5)
        
        tk.Label(left_panel, text="Content / Details:", bg=COLORS['background']).pack(anchor="w", padx=10, pady=5)
        self.content_text = tk.Text(left_panel, height=10, width=40)
        self.content_text.pack(fill="both", expand=True, padx=10, pady=5)
        
        tk.Button(left_panel, text="📢 Post Announcement", command=self.post_announcement, bg=COLORS['success'], fg='white', font=FONTS['bold']).pack(fill="x", padx=10, pady=20)

        # Right Panel: List
        right_panel = tk.LabelFrame(main_frame, text="Recent Announcements", bg=COLORS['background'], font=FONTS['bold'])
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Using a Canvas for card-like list
        self.canvas = tk.Canvas(right_panel, bg=COLORS['background'])
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=self.canvas.yview)
        self.list_frame = tk.Frame(self.canvas, bg=COLORS['background'])
        
        self.list_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def post_announcement(self):
        title = self.title_entry.get()
        role = self.role_cb.get()
        prio = self.prio_cb.get()
        content = self.content_text.get("1.0", "end-1c")
        s_date = self.start_date.get_date()
        e_date = self.end_date.get_date()
        
        if not title or not content:
            messagebox.showwarning("Validation", "Title and Content are required.")
            return
            
        try:
            # Map UI Role to Database Role
            role_map = {
                "All": "All",
                "Student": "student",
                "Teacher": "teacher",
                "Family / Parent": "family",
                "Admin": "admin"
            }
            db_role = role_map.get(role, "All")

            # Schema: id, created_by, title, content, target_role, priority, is_active, start_date, end_date, created_at
            query = """
                INSERT INTO announcements 
                (created_by, title, content, target_role, priority, is_active, start_date, end_date) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            execute_query(query, (self.user_id, title, content, db_role, prio, True, s_date, e_date))
            messagebox.showinfo("Success", "Announcement posted successfully!")
            self.clear_form()
            self.load_announcements()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to post: {e}")

    def clear_form(self):
        self.title_entry.delete(0, 'end')
        self.content_text.delete("1.0", "end")
        self.role_cb.set("All")
        self.prio_cb.set("Normal")
        self.start_date.set_date(datetime.now())
        self.end_date.set_date(datetime.now())

    def load_announcements(self):
        # Clear list
        for widget in self.list_frame.winfo_children():
            widget.destroy()
            
        try:
            # Fetch per new schema
            rows = execute_query("SELECT id, title, target_role, priority, content, start_date, end_date, created_at FROM announcements ORDER BY created_at DESC", fetch=True)
            if not rows:
                tk.Label(self.list_frame, text="No announcements yet.", bg=COLORS['background']).pack(pady=20)
                return
                
            for r in rows:
                id, title, role, prio, content, sdate, edate, cdate = r
                
                # Card
                card = tk.Frame(self.list_frame, bg='white', relief="raised", bd=1)
                card.pack(fill="x", padx=10, pady=5)
                
                # Header line
                h_frame = tk.Frame(card, bg='white')
                h_frame.pack(fill="x", padx=5, pady=5)
                
                # Color code
                prio_color = COLORS['primary']
                if prio == 'Urgent': prio_color = COLORS['danger']
                elif prio == 'High': prio_color = COLORS['warning']
                
                tk.Label(h_frame, text=title, font=("Helvetica", 12, "bold"), bg='white', fg=COLORS['text_dark']).pack(side="left")
                tk.Label(h_frame, text=f"{role} | {prio}", bg=prio_color, fg='white', padx=5, font=FONTS['small']).pack(side="right")
                
                # Date line
                d_frame = tk.Frame(card, bg='white')
                d_frame.pack(fill="x", padx=5)
                tk.Label(d_frame, text=f"Active: {sdate} to {edate}", font=FONTS['small'], fg='gray', bg='white').pack(side="left")
                
                tk.Label(card, text=content, bg='white', justify="left", wraplength=400).pack(fill="x", padx=5, pady=5)
                
                # Delete btn
                tk.Button(card, text="Delete", command=lambda x=id: self.delete_announcement(x), bg=COLORS['danger'], fg='white', font=("Arial", 8)).pack(side="right", padx=5, pady=5)
                
        except Exception as e:
            print(f"Error loading announcements: {e}")

    def delete_announcement(self, ann_id):
        if messagebox.askyesno("Confirm", "Delete this announcement?"):
            execute_query("DELETE FROM announcements WHERE id=%s", (ann_id,))
            self.load_announcements()
