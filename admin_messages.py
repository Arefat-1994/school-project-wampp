"""Admin Messages and Announcements"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from config import COLORS, FONTS
from utils import execute_query, center_window

class AdminMessages:
    def __init__(self, user_id, username):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Messages")
        self.window.geometry("900x600")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 900, 600)
        
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Admin Messages", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=20, pady=20)
        
        inbox_frame = tk.Frame(notebook, bg=COLORS['background'])
        notebook.add(inbox_frame, text="Inbox")
        
        send_frame = tk.Frame(notebook, bg=COLORS['background'])
        notebook.add(send_frame, text="Send Message")
        
        # Inbox
        columns = ("From", "Subject", "Date")
        tree = ttk.Treeview(inbox_frame, columns=columns, show="headings", height=20)
        for col in columns:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Mouse Wheel Support
        tree.bind("<MouseWheel>", lambda e: tree.yview_scroll(int(-1*(e.delta/120)), "units"))
        tree.bind("<Button-4>", lambda e: tree.yview_scroll(-1, "units"))
        tree.bind("<Button-5>", lambda e: tree.yview_scroll(1, "units"))
        
        query = """
            SELECT u.username, m.subject, m.sent_at
            FROM messages m
            JOIN message_recipients mr ON m.id = mr.message_id
            JOIN users u ON m.sender_id = u.id
            WHERE mr.recipient_id = %s
            ORDER BY m.sent_at DESC
        """
        messages = execute_query(query, (self.user_id,), fetch=True)
        if messages:
            for msg in messages:
                tree.insert("", "end", values=msg)
        
        # Send
        form = tk.Frame(send_frame, bg=COLORS['background'])
        form.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(form, text="To (Role):", bg=COLORS['background']).grid(row=0, column=0, sticky="w", pady=5)
        role_combo = ttk.Combobox(form, values=["All", "student", "teacher", "family"], state="readonly", width=30)
        role_combo.set("All")
        role_combo.grid(row=0, column=1, sticky="w", pady=5)
        
        tk.Label(form, text="Subject:", bg=COLORS['background']).grid(row=1, column=0, sticky="w", pady=5)
        subject_entry = ttk.Entry(form, width=50)
        subject_entry.grid(row=1, column=1, sticky="ew", pady=5)
        
        tk.Label(form, text="Message:", bg=COLORS['background']).grid(row=2, column=0, sticky="nw", pady=5)
        message_text = scrolledtext.ScrolledText(form, height=15, wrap=tk.WORD)
        message_text.grid(row=2, column=1, sticky="nsew", pady=5)
        
        def send():
            subject = subject_entry.get()
            message = message_text.get(1.0, tk.END).strip()
            role = role_combo.get()
            
            if not subject or not message:
                messagebox.showwarning("Required", "Fill all fields.")
                return
            
            # Insert message
            msg_query = "INSERT INTO messages (sender_id, subject, message_body, message_type) VALUES (%s, %s, %s, 'Announcement')"
            msg_id = execute_query(msg_query, (self.user_id, subject, message))
            
            if msg_id:
                # Get recipients
                if role == "All":
                    recip_query = "SELECT id FROM users WHERE role != 'admin'"
                else:
                    recip_query = "SELECT id FROM users WHERE role = %s"
                    recipients = execute_query(recip_query, (role,), fetch=True)
                
                if role == "All":
                    recipients = execute_query(recip_query, fetch=True)
                
                # Insert recipients
                for recip in recipients:
                    execute_query("INSERT INTO message_recipients (message_id, recipient_id) VALUES (%s, %s)", (msg_id, recip[0]))
                
                messagebox.showinfo("Success", f"Message sent to {len(recipients)} users!")
                subject_entry.delete(0, tk.END)
                message_text.delete(1.0, tk.END)
        
        tk.Button(form, text="Send Message", bg=COLORS['success'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=send).grid(row=3, column=1, sticky="e", pady=10)
        
        form.columnconfigure(1, weight=1)
        form.rowconfigure(2, weight=1)

class AdminAnnouncements:
    def __init__(self, user_id):
        messagebox.showinfo("Announcements", "Use Messages > Send Message to create announcements.")

class AdminReports:
    def __init__(self, user_id):
        from utils import export_to_excel
        
        self.window = tk.Toplevel()
        self.window.title("Reports")
        self.window.geometry("600x400")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 600, 400)
        
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Generate Reports", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(expand=True)
        
        reports = [
            ("Student Enrollment Report", "SELECT * FROM students", ["ID", "User", "Student ID", "First", "Last", "DOB", "Gender", "Email", "Phone", "Address", "City", "State", "Postal", "Profile", "Admission", "Year", "Sem", "Status"]),
            ("Teacher Report", "SELECT * FROM teachers", ["ID", "User", "Teacher ID", "First", "Last", "DOB", "Gender", "Email", "Phone", "Dept", "Qual", "Spec", "Profile", "Hire", "Status"]),
            ("Course Report", "SELECT * FROM courses", ["ID", "Code", "Name", "Dept", "Credits", "Desc", "Year", "Sem", "Max", "Active"]),
            ("Results Report", "SELECT * FROM view_student_results", ["ID", "Enroll", "Student", "Course", "Teacher", "Year", "Sem", "Mid", "Final", "Assign", "Total", "Grade", "GP", "Remarks", "Date", "Published", "Student First", "Student Last", "Student ID", "Course Code", "Course Name", "Credits", "Teacher First", "Teacher Last"])
        ]
        
        for name, query, cols in reports:
            tk.Button(btn_frame, text=name, bg=COLORS['primary'], fg=COLORS['white'], 
                     font=FONTS['normal'], width=30, height=2,
                     command=lambda q=query, c=cols, n=name: self.generate(q, c, n)).pack(pady=10)
    
    def generate(self, query, cols, name):
        data = execute_query(query, fetch=True)
        if data:
            from utils import export_to_excel
            export_to_excel(data, cols, f"{name.replace(' ', '_')}.xlsx")
