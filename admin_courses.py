"""
Admin Courses - Management of Grade-Level Subjects
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from config import COLORS, FONTS, ACADEMIC_YEAR
from utils import execute_query, center_window

class AdminCourses:
    def __init__(self, user_id):
        self.window = tk.Toplevel()
        self.window.title("Manage Courses & Subjects")
        self.window.geometry("1100x700")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1100, 700)
        
        self.selected_grade = tk.StringVar(value="Grade 1")
        self.grade_map = {
            "KG O": "kg_o", "KG 1": "kg_1", "KG 2": "kg_2", "KG 3": "kg_3",
            "Grade 1": "grade_1", "Grade 2": "grade_2", "Grade 3": "grade_3", "Grade 4": "grade_4",
            "Grade 5": "grade_5", "Grade 6": "grade_6", "Grade 7": "grade_7", "Grade 8": "grade_8",
            "Grade 9": "grade_9", "Grade 10": "grade_10",
            "Grade 11 Natural": "grade_11_natural", "Grade 12 Natural": "grade_12_natural",
            "Grade 11 Social": "grade_11_social", "Grade 12 Social": "grade_12_social"
        }
        self.selected_semester = tk.StringVar(value="1")
        
        self.create_ui()
        
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="Subject Management", bg=COLORS['primary'], 
                fg=COLORS['white'], font=FONTS['header']).pack(side="left", padx=20, pady=15)
        
        # Toolbar
        toolbar = tk.Frame(self.window, bg=COLORS['white'], padx=10, pady=10)
        toolbar.pack(fill="x")
        
        tk.Label(toolbar, text="Select Grade:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=5)
        
        grade_cb = ttk.Combobox(toolbar, textvariable=self.selected_grade, values=list(self.grade_map.keys()), state="readonly", width=30)
        grade_cb.pack(side="left", padx=5)
        grade_cb.bind("<<ComboboxSelected>>", self.load_subjects)
        
        tk.Label(toolbar, text="Semester:", bg=COLORS['white'], font=FONTS['bold']).pack(side="left", padx=5)
        self.semester_cb = ttk.Combobox(toolbar, textvariable=self.selected_semester, values=["1", "2"], state="readonly", width=5)
        self.semester_cb.pack(side="left", padx=5)
        self.semester_cb.bind("<<ComboboxSelected>>", lambda e: self.update_reg_status())
        
        tk.Button(toolbar, text="Refresh", bg=COLORS['info'], fg=COLORS['white'], 
                 command=self.load_subjects).pack(side="left", padx=20)
                 
        # Registration Status Control
        self.reg_status_label = tk.Label(toolbar, text="Registration: Unknown", font=FONTS['bold'], width=25)
        self.reg_status_label.pack(side="right", padx=10)
        
        self.toggle_btn = tk.Button(toolbar, text="Toggle", width=15)
        self.toggle_btn.pack(side="right", padx=5)
        
        # Content
        content = tk.Frame(self.window, bg=COLORS['background'])
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Treeview
        columns = ("#", "Subject Name", "Level Code")
        self.tree = ttk.Treeview(content, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("#", text="#", anchor="center")
        self.tree.heading("Subject Name", text="Subject Name", anchor="w")
        self.tree.heading("Level Code", text="Level Code", anchor="center")
        
        self.tree.column("#", width=50, anchor="center")
        self.tree.column("Subject Name", width=400, anchor="w")
        self.tree.column("Level Code", width=100, anchor="center")
        
        scrollbar = ttk.Scrollbar(content, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Action Buttons
        btn_frame = tk.Frame(self.window, bg=COLORS['background'], pady=10)
        btn_frame.pack(fill="x", padx=20)
        
        tk.Button(btn_frame, text="Add Subject", bg=COLORS['success'], fg=COLORS['white'], width=15,
                 command=self.add_subject).pack(side="left", padx=5)
                 
        tk.Button(btn_frame, text="Edit Subject", bg=COLORS['warning'], fg=COLORS['text_dark'], width=15,
                 command=self.edit_subject).pack(side="left", padx=5)
                 
        tk.Button(btn_frame, text="Delete Subject", bg=COLORS['danger'], fg=COLORS['white'], width=15,
                 command=self.delete_subject).pack(side="left", padx=5)

        # Initial Load
        self.load_subjects()
        
    def get_current_table(self):
        return self.grade_map.get(self.selected_grade.get())

    def update_reg_status(self):
        semester = self.selected_semester.get()
        try:
            query = "SELECT registration_status FROM registration_settings WHERE academic_year = %s AND semester = %s"
            result = execute_query(query, (ACADEMIC_YEAR, semester), fetch=True, fetch_one=True)
            
            is_open = False
            if result:
                is_open = (result[0] == 'OPEN')
            else:
                # If no record exists, create it safely
                try:
                    execute_query("INSERT INTO registration_settings (registration_status, academic_year, semester) VALUES ('OPEN', %s, %s)", (ACADEMIC_YEAR, semester))
                    is_open = True
                except:
                    pass
                
            if is_open:
                if self.reg_status_label.winfo_exists():
                    self.reg_status_label.config(text=f"Sem {semester} ({ACADEMIC_YEAR}): OPEN", fg=COLORS['success'], bg='#e8f5e9')
                if self.toggle_btn.winfo_exists():
                    self.toggle_btn.config(text="Close Registration", command=lambda: self.set_registration('CLOSED'), bg=COLORS['danger'], fg=COLORS['white'])
            else:
                if self.reg_status_label.winfo_exists():
                    self.reg_status_label.config(text=f"Sem {semester} ({ACADEMIC_YEAR}): CLOSED", fg=COLORS['danger'], bg='#ffebee')
                if self.toggle_btn.winfo_exists():
                    self.toggle_btn.config(text="Open Registration", command=lambda: self.set_registration('OPEN'), bg=COLORS['success'], fg=COLORS['white'])
        except Exception as e:
            print(f"Error checking status: {e}")
            if self.reg_status_label.winfo_exists():
                self.reg_status_label.config(text="Status Error", fg='red')

    def set_registration(self, status):
        semester = self.selected_semester.get()
        try:
            query = "UPDATE registration_settings SET registration_status = %s WHERE academic_year = %s AND semester = %s"
            execute_query(query, (status, ACADEMIC_YEAR, semester))
            self.update_reg_status()
            messagebox.showinfo("Success", f"Registration is now {status} for Semester {semester}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update settings: {e}")

    def load_subjects(self, event=None):
        table_name = self.get_current_table()
        if not table_name: return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            query = f"SELECT subject_id, subject_name, level FROM {table_name}"
            subjects = execute_query(query, fetch=True)
            if subjects:
                for i, sub in enumerate(subjects, 1):
                    # Keep subject_id in the values but hidden or used for logic? 
                    # The original ID column was used for CRUD.
                    # We'll keep the subject_id as the first value for CRUD logic but display the index 'i' in the first column.
                    # Actually, the treeview values can store extra data.
                    self.tree.insert("", "end", values=(i, sub[1], sub[2]), tags=(sub[0],))
            
            self.update_reg_status()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load subjects: {e}")

    # CRUD Operations remain same...
    def add_subject(self):
        table_name = self.get_current_table()
        name = simpledialog.askstring("Add Subject", "Enter subject name:")
        if name:
            try:
                execute_query(f"INSERT INTO {table_name} (subject_name, level) VALUES (%s, %s)", (name, "1")) # default level 1?
                self.load_subjects()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def edit_subject(self):
        selected = self.tree.selection()
        if not selected: return
        item = self.tree.item(selected[0])
        name = simpledialog.askstring("Edit", "Name:", initialvalue=item['values'][1])
        if name:
            try:
                table_name = self.get_current_table()
                sub_id = self.tree.item(selected[0])['tags'][0]
                execute_query(f"UPDATE {table_name} SET subject_name=%s WHERE subject_id=%s", (name, sub_id))
                self.load_subjects()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def delete_subject(self):
        selected = self.tree.selection()
        if not selected: return
        item = self.tree.item(selected[0])
        if messagebox.askyesno("Confirm", "Delete?"):
            try:
                table_name = self.get_current_table()
                # Use tags[0] for actual subject_id
                sub_id = self.tree.item(selected[0])['tags'][0]
                execute_query(f"DELETE FROM {table_name} WHERE subject_id=%s", (sub_id,))
                self.load_subjects()
            except Exception as e:
                messagebox.showerror("Error", str(e))
