"""Family Meetings - View and respond to meeting requests"""
import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS
from utils import execute_query, center_window, format_datetime

class FamilyMeetings:
    def __init__(self, user_id, family_id):
        self.user_id = user_id
        self.family_id = family_id
        
        self.window = tk.Toplevel()
        self.window.title("Meetings")
        self.window.geometry("900x600")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 900, 600)
        
        self.create_ui()
    
    def create_ui(self):
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Meeting Requests", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        columns = ("Type", "Date", "Priority", "Title", "Content")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 300 if col == "Content" else 150 if col == "Title" else 100
            self.tree.column(col, width=width, anchor="w" if col in ["Title", "Content"] else "center")
        
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=20)
        scrollbar.pack(side="right", fill="y", pady=20, padx=(0, 20))
        
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(btn_frame, text="View Details", bg=COLORS['info'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.view_details).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Refresh", bg=COLORS['info'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.load_meetings).pack(side="left", padx=5)
        
        self.load_meetings()
    
    def load_meetings(self):
        self.tree.delete(*self.tree.get_children())
        
        # Query announcements instead of non-existent meetings table
        query = """
            SELECT id, 'Announcement', start_date, priority, title, content
            FROM announcements
            WHERE target_role IN ('Parent', 'All') AND is_active = TRUE
            ORDER BY created_at DESC
        """
        announcements = execute_query(query, fetch=True)
        
        if announcements:
            for ann in announcements:
                # ann: (id, type, date, priority, title, content)
                self.tree.insert("", "end", values=ann[1:], tags=(ann[0],))
    
    def view_details(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an announcement.")
            return
        
        item = self.tree.item(selected[0])
        title = item['values'][3]
        content = item['values'][4]
        
        messagebox.showinfo(title, content)
    
