"""Admin Applications - Review student applications"""
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from config import COLORS, FONTS
from utils import execute_query, center_window, create_user, get_absolute_path

class AdminApplications:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.window = tk.Toplevel()
        self.window.title("Review Applications")
        self.window.geometry("1200x800")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1200, 800)
        
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        tk.Label(header, text="Student Applications", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Close", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.window.destroy, width=10).pack(side="right", padx=20)
        tk.Button(header, text="Refresh", bg=COLORS['info'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.load_applications, width=10).pack(side="right", padx=5)
        
        # Filter frame
        filter_frame = tk.Frame(self.window, bg=COLORS['background'])
        filter_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(filter_frame, text="Filter by Status:", bg=COLORS['background'], 
                font=FONTS['bold']).pack(side="left", padx=5)
        self.status_filter = ttk.Combobox(filter_frame, values=["All", "Submitted", "Under Review", "Approved", "Rejected"], width=15)
        self.status_filter.set("All")
        self.status_filter.pack(side="left", padx=5)
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.load_applications())
        
        tk.Label(filter_frame, text="Search:", bg=COLORS['background'], 
                font=FONTS['bold']).pack(side="left", padx=(20, 5))
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame, textvariable=self.search_var, width=25, font=FONTS['normal'])
        search_entry.pack(side="left", padx=5)
        tk.Button(filter_frame, text="Search", bg=COLORS['primary'], fg=COLORS['white'],
                 command=self.load_applications).pack(side="left", padx=5)
        
        # Main content - split view
        main_frame = tk.Frame(self.window, bg=COLORS['background'])
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left side - Applications list
        left_frame = tk.Frame(main_frame, bg=COLORS['background'])
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        columns = ("ID", "Student ID", "Name", "Email", "Grade", "Status", "Submitted")
        self.tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=20)
        
        widths = {"ID": 50, "Student ID": 100, "Name": 150, "Email": 180, "Grade": 80, "Status": 100, "Submitted": 120}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths.get(col, 100), anchor="center")
        
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse Wheel Support
        self.tree.bind("<MouseWheel>", lambda e: self.tree.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.tree.bind("<Button-4>", lambda e: self.tree.yview_scroll(-1, "units"))
        self.tree.bind("<Button-5>", lambda e: self.tree.yview_scroll(1, "units"))
        
        # Right side - Details panel
        right_frame = tk.Frame(main_frame, bg=COLORS['background'], width=400)
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        right_frame.pack_propagate(False)
        
        # Details section
        details_label = tk.LabelFrame(right_frame, text="Application Details", bg=COLORS['background'], font=FONTS['bold'])
        details_label.pack(fill="both", expand=True, pady=(0, 10))
        
        self.details_text = scrolledtext.ScrolledText(details_label, height=20, wrap=tk.WORD, font=FONTS['small'])
        self.details_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Documents section
        docs_label = tk.LabelFrame(right_frame, text="Documents", bg=COLORS['background'], font=FONTS['bold'])
        docs_label.pack(fill="x", pady=10)
        
        self.docs_tree = ttk.Treeview(docs_label, columns=("Type", "Path"), show="headings", height=5)
        self.docs_tree.heading("Type", text="Document Type")
        self.docs_tree.heading("Path", text="File Path")
        self.docs_tree.column("Type", width=120)
        self.docs_tree.column("Path", width=250)
        self.docs_tree.pack(fill="x", padx=10, pady=5)
        
        tk.Button(docs_label, text="Open Document", bg=COLORS['info'], fg=COLORS['white'],
                 command=self.open_selected_document).pack(padx=10, pady=5)
        
        # Action buttons
        btn_frame = tk.Frame(self.window, bg=COLORS['background'])
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(btn_frame, text="View Full Application", bg=COLORS['primary'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.view_full_application, width=18).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Approve", bg=COLORS['success'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=lambda: self.update_status('Approved'), width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Reject", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=lambda: self.update_status('Rejected'), width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Under Review", bg=COLORS['warning'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=lambda: self.update_status('Under Review'), width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", bg=COLORS['danger'], fg=COLORS['white'], 
                 font=FONTS['bold'], command=self.delete_application, width=12).pack(side="right", padx=5)
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.load_applications()
    
    def load_applications(self):
        """Load applications from the applications table"""
        self.tree.delete(*self.tree.get_children())
        
        search = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        
        query = """
            SELECT id, student_id, CONCAT(first_name, ' ', last_name), email, 
                   selected_grade, application_status, submitted_at
            FROM applications
            WHERE LOWER(CONCAT(COALESCE(first_name, ''), ' ', COALESCE(last_name, ''), ' ', COALESCE(student_id, ''))) LIKE %s
        """
        params = [f"%{search}%"]
        
        if status_filter != "All":
            query += " AND application_status = %s"
            params.append(status_filter)
        
        query += " ORDER BY submitted_at DESC"
        
        apps = execute_query(query, tuple(params), fetch=True)
        
        if apps:
            for app in apps:
                self.tree.insert("", "end", values=app)
    
    def on_select(self, event):
        """Display details when an application is selected"""
        selected = self.tree.selection()
        if not selected:
            return
        
        app_id = self.tree.item(selected[0])['values'][0]
        
        # Query all application fields
        query = """
            SELECT id, user_id, student_id, first_name, last_name, date_of_birth, gender, 
                   nationality, email, phone, address, city, state, postal_code,
                   father_name, father_occupation, father_phone, father_email,
                   mother_name, mother_occupation, mother_phone, mother_email,
                   guardian_name, guardian_relation, guardian_phone, guardian_email,
                   application_status, is_locked, submitted_at,
                   student_photo_path, father_photo_path, mother_photo_path, 
                   student_id_path, grade_certificate_path, selected_grade,
                   reviewed_by, reviewed_at, review_notes
            FROM applications WHERE id=%s
        """
        app = execute_query(query, (app_id,), fetch=True, fetch_one=True)
        
        if app:
            # Format details with proper indices
            details = f"""
=== STUDENT INFORMATION ===
ID: {app[0]}
Student ID: {app[2] or 'Not assigned'}
Name: {app[3]} {app[4]}
Date of Birth: {app[5] or 'N/A'}
Gender: {app[6] or 'N/A'}
Nationality: {app[7] or 'N/A'}
Email: {app[8] or 'N/A'}
Phone: {app[9] or 'N/A'}
Address: {app[10]}, {app[11]}, {app[12]} {app[13]}

=== PARENT INFORMATION ===
Father: {app[14] or 'N/A'} ({app[15] or 'N/A'})
  Phone: {app[16] or 'N/A'} | Email: {app[17] or 'N/A'}
  
Mother: {app[18] or 'N/A'} ({app[19] or 'N/A'})
  Phone: {app[20] or 'N/A'} | Email: {app[21] or 'N/A'}

Guardian: {app[22] or 'N/A'} ({app[23] or 'N/A'})
  Phone: {app[24] or 'N/A'} | Email: {app[25] or 'N/A'}

=== APPLICATION STATUS ===
Grade Applied: {app[34] or 'N/A'}
Status: {app[26] or 'Pending'}
Submitted: {app[28] or 'N/A'}
Reviewed By: {app[35] or 'Not yet reviewed'}
Reviewed At: {app[36] or 'N/A'}
"""
            
            # Add review notes if present
            if app[37]:
                details += f"\n=== REVIEW NOTES ===\n{app[37]}"
            
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(1.0, details)
            
            # Load documents
            self.load_documents(app)
    
    def load_documents(self, app_data):
        """Load documents from the application data (direct columns in applications table)"""
        self.docs_tree.delete(*self.docs_tree.get_children())
        
        # Document paths are at specific indices in the query result
        # student_photo_path: 29, father_photo_path: 30, mother_photo_path: 31
        # student_id_path: 32, grade_certificate_path: 33
        docs = [
            ("Student Photo", app_data[29]),
            ("Father Photo", app_data[30]),
            ("Mother Photo", app_data[31]),
            ("Student ID", app_data[32]),
            ("Grade Certificate", app_data[33]),
        ]
        
        for doc_type, path in docs:
            if path:
                self.docs_tree.insert('', 'end', values=(doc_type, path))
    
    def open_selected_document(self):
        """Open the selected document file"""
        sel = self.docs_tree.selection()
        if not sel:
            messagebox.showwarning('No Selection', 'Please select a document to open.')
            return
        
        path = self.docs_tree.item(sel[0])['values'][1]
        if not path:
            messagebox.showwarning('Missing Path', 'No file path specified.')
            return
        
        # Convert to absolute path if relative
        abs_path = get_absolute_path(path)
        
        if abs_path and os.path.exists(abs_path):
            try:
                os.startfile(abs_path)
            except Exception as e:
                messagebox.showerror('Error', f'Failed to open file:\n{e}')
        else:
            messagebox.showwarning('Missing File', f'File not found:\n{abs_path}')
    
    def view_full_application(self):
        """Open the full application form in view mode"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an application to view.")
            return
        
        app_id = self.tree.item(selected[0])['values'][0]
        
        from student_application import StudentApplication
        StudentApplication(self.user_id, student_id=None, application_id=app_id)
    
    def update_status(self, status):
        """Update application status with review notes"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an application.")
            return
        
        app_id = self.tree.item(selected[0])['values'][0]
        
        # Prompt for review notes
        notes = self.prompt_review_notes(status)
        if notes is None:
            return  # User cancelled
        
        try:
            if status == 'Approved':
                # Ask if they want to create a student account
                create_account = messagebox.askyesno("Create Student", 
                    "Do you want to create a student account from this application?")
                
                if create_account:
                    # Fetch application data for creating student
                    app = execute_query("""
                        SELECT id, student_id, first_name, last_name, selected_grade, email, phone, address, city, state, postal_code
                        FROM applications WHERE id=%s
                    """, (app_id,), fetch=True, fetch_one=True)
                    
                    if app:
                        # NEW: Generate student_id if missing
                        student_id_code = app[1]
                        if not student_id_code:
                            from utils import generate_student_id
                            student_id_code = generate_student_id()
                            # Update applications table so the link is preserved
                            execute_query("UPDATE applications SET student_id = %s WHERE id = %s", (student_id_code, app_id))
                            # Sync to student_registrations if it exists
                            execute_query("UPDATE student_registrations SET student_id = %s WHERE application_id = %s", (student_id_code, app_id))

                        first_name = app[2]
                        last_name = app[3]
                        grade = app[4]
                        email = app[5]
                        phone = app[6]
                        address = app[7]
                        city = app[8]
                        state = app[9]
                        postal = app[10]
                        
                        # Create username
                        username = (email.split('@')[0] if email else student_id_code)
                        
                        # Create user account
                        user_id = create_user(username, "student123", 'student')
                        
                        if user_id:
                            # Create student record
                            student_query = """
                                INSERT INTO students (user_id, student_id, first_name, last_name, 
                                                     email, phone, address, city, state, postal_code, status)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Active')
                            """
                            execute_query(student_query, (user_id, student_id_code, first_name, last_name,
                                                         email, phone, address, city, state, postal))
                            
                            # Also register them for their selected grade
                            from config import ACADEMIC_YEAR
                            execute_query("""
                                INSERT INTO student_registrations (application_id, student_id, first_name, last_name, grade_level, academic_year, semester, registration_status)
                                VALUES (%s, %s, %s, %s, %s, %s, 'I', 'Registered')
                                ON DUPLICATE KEY UPDATE student_id = %s
                            """, (app_id, student_id_code, first_name, last_name, grade, ACADEMIC_YEAR, student_id_code))

                            messagebox.showinfo("Account Created", 
                                f"Student account created!\n\nStudent ID: {student_id_code}\nUsername: {username}\nPassword: student123")
            
            # Update application status
            execute_query("""
                UPDATE applications 
                SET application_status=%s, reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP, review_notes=%s
                WHERE id=%s
            """, (status, self.user_id, notes, app_id))
            
            messagebox.showinfo("Success", f"Application {status}!")
            self.load_applications()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update application:\n{e}")
    
    def prompt_review_notes(self, status_label):
        """Open a dialog to collect review notes"""
        dlg = tk.Toplevel(self.window)
        dlg.transient(self.window)
        dlg.grab_set()
        dlg.title(f"Review Notes - {status_label}")
        dlg.geometry("500x250")
        center_window(dlg, 500, 250)
        
        tk.Label(dlg, text=f"Enter review notes for: {status_label}", font=FONTS['bold']).pack(padx=10, pady=10)
        notes_box = scrolledtext.ScrolledText(dlg, wrap=tk.WORD, height=8)
        notes_box.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        result = {'notes': None}
        
        def on_ok():
            result['notes'] = notes_box.get(1.0, tk.END).strip()
            dlg.destroy()
        
        def on_cancel():
            result['notes'] = None
            dlg.destroy()
        
        btn_frame = tk.Frame(dlg)
        btn_frame.pack(fill='x', padx=10, pady=10)
        tk.Button(btn_frame, text='Save Notes', bg=COLORS['success'], fg=COLORS['white'], 
                 command=on_ok, width=12).pack(side='left', padx=5)
        tk.Button(btn_frame, text='Cancel', bg=COLORS['danger'], fg=COLORS['white'], 
                 command=on_cancel, width=12).pack(side='left', padx=5)
        
        self.window.wait_window(dlg)
        return result['notes']

    def delete_application(self):
        """Delete selective application with warning"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an application to delete.")
            return
        
        item = self.tree.item(selected[0])
        app_id = item['values'][0]
        student_name = item['values'][2]
        
        if not messagebox.askyesno("Warning", f"Are you sure you want to delete the application for '{student_name}'?\nThis action cannot be undone."):
            return
            
        try:
            # Cascading delete from registrations since we use application_id as a link
            execute_query("DELETE FROM student_registrations WHERE application_id=%s", (app_id,))
            # Now delete the application
            execute_query("DELETE FROM applications WHERE id=%s", (app_id,))
            
            messagebox.showinfo("Success", "Application and associated registrations deleted successfully.")
            self.load_applications()
            self.details_text.delete(1.0, tk.END)
            self.docs_tree.delete(*self.docs_tree.get_children())
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete application: {e}")

    def logout(self):
        self.window.destroy()

