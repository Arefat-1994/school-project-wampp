"""
Student Messages - Send and Receive Messages
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from config import COLORS, FONTS
from utils import execute_query, center_window, format_datetime

class StudentMessages:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        
        self.window = tk.Toplevel()
        self.window.title("Messages")
        self.window.geometry("900x600")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 900, 600)
        
        self.create_ui()
    
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Messages", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        
        # Notebook
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Inbox tab
        inbox_frame = tk.Frame(notebook, bg=COLORS['background'])
        notebook.add(inbox_frame, text="Inbox")
        self.create_inbox_tab(inbox_frame)
        
        # Send message tab
        send_frame = tk.Frame(notebook, bg=COLORS['background'])
        notebook.add(send_frame, text="Send Message")
        self.create_send_tab(send_frame)
    
    def create_inbox_tab(self, parent):
        # Messages list
        columns = ("From", "Subject", "Date", "Status")
        self.inbox_tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.inbox_tree.heading(col, text=col)
            width = 250 if col == "Subject" else 150
            self.inbox_tree.column(col, width=width, anchor="w" if col in ["From", "Subject"] else "center")
        
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.inbox_tree.yview)
        self.inbox_tree.configure(yscrollcommand=scrollbar.set)
        
        self.inbox_tree.pack(side="top", fill="x", padx=10, pady=10)
        
        # Message content
        tk.Label(parent, text="Message Content:", bg=COLORS['background'], font=FONTS['bold']).pack(anchor="w", padx=10)
        self.message_text = scrolledtext.ScrolledText(parent, height=15, wrap=tk.WORD, font=FONTS['normal'])
        self.message_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Buttons
        btn_frame = tk.Frame(parent, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(btn_frame, text="Refresh", bg=COLORS['info'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.load_inbox).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Mark as Read", bg=COLORS['success'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.mark_as_read).pack(side="left", padx=5)
        
        self.inbox_tree.bind("<<TreeviewSelect>>", self.on_message_select)
        self.load_inbox()
    
    def create_send_tab(self, parent):
        form_frame = tk.Frame(parent, bg=COLORS['background'])
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # To (admin only for students)
        tk.Label(form_frame, text="To:", bg=COLORS['background'], font=FONTS['normal']).grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(form_frame, text="Admin", bg=COLORS['background'], font=FONTS['bold']).grid(row=0, column=1, sticky="w", pady=5)
        
        # Subject
        tk.Label(form_frame, text="Subject:", bg=COLORS['background'], font=FONTS['normal']).grid(row=1, column=0, sticky="w", pady=5)
        self.subject_entry = ttk.Entry(form_frame, width=50, font=FONTS['normal'])
        self.subject_entry.grid(row=1, column=1, sticky="ew", pady=5)
        
        # Message
        tk.Label(form_frame, text="Message:", bg=COLORS['background'], font=FONTS['normal']).grid(row=2, column=0, sticky="nw", pady=5)
        self.send_message_text = scrolledtext.ScrolledText(form_frame, height=15, wrap=tk.WORD, font=FONTS['normal'])
        self.send_message_text.grid(row=2, column=1, sticky="nsew", pady=5)
        
        # Send button
        tk.Button(form_frame, text="Send Message", bg=COLORS['success'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.send_message, width=15).grid(row=3, column=1, sticky="e", pady=10)
        
        form_frame.columnconfigure(1, weight=1)
        form_frame.rowconfigure(2, weight=1)
    
    def load_inbox(self):
        self.inbox_tree.delete(*self.inbox_tree.get_children())
        
        query = """
            SELECT m.id, u.username, m.subject, m.sent_at, mr.is_read, m.message_body
            FROM messages m
            JOIN message_recipients mr ON m.id = mr.message_id
            JOIN users u ON m.sender_id = u.id
            WHERE mr.recipient_id = %s AND mr.is_deleted = FALSE
            ORDER BY m.sent_at DESC
        """
        messages = execute_query(query, (self.user_id,), fetch=True)
        
        if messages:
            for msg in messages:
                status = "Read" if msg[4] else "Unread"
                self.inbox_tree.insert("", "end", values=(msg[1], msg[2], format_datetime(msg[3]), status), 
                                      tags=(msg[0], msg[5]))
    
    def on_message_select(self, event):
        selected = self.inbox_tree.selection()
        if selected:
            message_body = self.inbox_tree.item(selected[0])['tags'][1]
            self.message_text.delete(1.0, tk.END)
            self.message_text.insert(1.0, message_body)
    
    def mark_as_read(self):
        selected = self.inbox_tree.selection()
        if not selected:
            return
        
        message_id = self.inbox_tree.item(selected[0])['tags'][0]
        query = "UPDATE message_recipients SET is_read=TRUE, read_at=CURRENT_TIMESTAMP WHERE message_id=%s AND recipient_id=%s"
        execute_query(query, (message_id, self.user_id))
        self.load_inbox()
    
    def send_message(self):
        subject = self.subject_entry.get().strip()
        message = self.send_message_text.get(1.0, tk.END).strip()
        
        if not subject or not message:
            messagebox.showwarning("Required Fields", "Please fill in subject and message.")
            return
        
        # Get admin user ID
        admin_query = "SELECT id FROM users WHERE role='admin' LIMIT 1"
        admin = execute_query(admin_query, fetch=True, fetch_one=True)
        
        if not admin:
            messagebox.showerror("Error", "No admin user found.")
            return
        
        # Insert message
        msg_query = "INSERT INTO messages (sender_id, subject, message_body) VALUES (%s, %s, %s)"
        message_id = execute_query(msg_query, (self.user_id, subject, message))
        
        if message_id:
            # Insert recipient
            recip_query = "INSERT INTO message_recipients (message_id, recipient_id) VALUES (%s, %s)"
            execute_query(recip_query, (message_id, admin[0]))
            
            messagebox.showinfo("Success", "Message sent successfully!")
            self.subject_entry.delete(0, tk.END)
            self.send_message_text.delete(1.0, tk.END)
