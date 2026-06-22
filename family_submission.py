
import tkinter as tk
from tkinter import ttk, messagebox
import re
from config import COLORS, FONTS
from utils import execute_query, center_window
from datetime import datetime


class FamilySubmission:
    def __init__(self, user_id, family_id=None):
        self.user_id = user_id
        self.family_id = family_id
        self.family_data = None
        self.linked_students = []
        
        self.window = tk.Toplevel()
        self.window.title("Submit Application")
        self.window.geometry("550x500")
        self.window.minsize(450, 400)
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 550, 500)
        
        self.load_data()
        self.create_ui()
        
    def load_data(self):
        query = "SELECT guardian_name, guardian_phone, emergency_contact FROM families WHERE user_id = %s"
        self.family_data = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
        
        if self.family_data:
            g_name = self.family_data[0]
            g_phone = self.family_data[1]
            # Robust matching: ignore ALL common formatting in phones, trim and lower-case names.
            if g_name and g_phone:
                # Clean the search phone: remove spaces, dashes, dots, parens, and plus signs

                clean_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(g_phone))
                
                student_query = """
                    SELECT first_name, last_name, student_id, selected_grade 
                    FROM applications 
                    WHERE (
                        LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))
                        OR LOWER(TRIM(father_name)) = LOWER(TRIM(%s))
                        OR LOWER(TRIM(mother_name)) = LOWER(TRIM(%s))
                    )
                    AND (
                        REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(guardian_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(father_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(mother_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                        OR REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                    )
                """
                params = (g_name, g_name, g_name, 
                          clean_phone, clean_phone, clean_phone, clean_phone)
                self.linked_students = execute_query(student_query, params, fetch=True) or []





    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=45)
        header.pack(fill="x")
        tk.Label(header, text="🚀 Final Submission", bg=COLORS['primary'], 
                fg=COLORS['white'], font=("Segoe UI", 12, "bold")).pack(pady=10)
        
        content = tk.Frame(self.window, bg=COLORS['background'], padx=25, pady=20)
        content.pack(fill="both", expand=True)
        
        if not self.family_data or not self.family_data[0]:
            tk.Label(content, text="⚠️ Profile Incomplete", font=("Segoe UI", 11, "bold"), 
                    fg=COLORS['danger'], bg=COLORS['background']).pack(pady=10)
            tk.Label(content, text="Please fill Guardian Name in Family Profile first.", 
                     font=("Segoe UI", 10), bg=COLORS['background']).pack()
            return

        # Summary - indices: 0=guardian_name, 1=guardian_phone, 2=emergency_contact
        summary = tk.LabelFrame(content, text="Summary", font=("Segoe UI", 10, "bold"), 
                               bg=COLORS['white'], padx=15, pady=15)
        summary.pack(fill="x")
        
        details = [
            ("Guardian:", self.family_data[0]),
            ("Phone:", self.family_data[1]),
            ("Emergency:", self.family_data[2]),
            ("Students:", f"{len(self.linked_students)} linked")
        ]

        
        for i, (lbl, val) in enumerate(details):
            tk.Label(summary, text=lbl, font=("Segoe UI", 9, "bold"), bg=COLORS['white']).grid(row=i, column=0, sticky="w", pady=2)
            tk.Label(summary, text=val or "N/A", font=("Segoe UI", 9), bg=COLORS['white']).grid(row=i, column=1, sticky="w", padx=15)

        # Warning
        warning = tk.Frame(content, bg="#fff3cd", padx=12, pady=12)
        warning.pack(fill="x", pady=20)
        tk.Label(warning, text="⚠️ Once submitted, profile will be LOCKED.", 
                 font=("Segoe UI", 9, "bold"), bg="#fff3cd", fg="#856404").pack(anchor="w")

        # Agreement
        self.agree_var = tk.BooleanVar()
        tk.Checkbutton(content, text="I confirm all info is correct and agree to lock.", 
                       variable=self.agree_var, bg=COLORS['background'], 
                       font=("Segoe UI", 9)).pack(pady=10)

        # Buttons
        btn_frame = tk.Frame(content, bg=COLORS['background'])
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="✅ Submit & Lock", bg=COLORS['success'], fg=COLORS['white'],
                 font=("Segoe UI", 10, "bold"), width=15, command=self.perform_submission).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Cancel", bg=COLORS['secondary'], fg=COLORS['white'],
                 font=("Segoe UI", 10), width=10, command=self.window.destroy).pack(side="left", padx=5)

    def perform_submission(self):
        if not self.agree_var.get():
            messagebox.showwarning("Agreement", "Please check the agreement box.")
            return
        
        # indices: 0=guardian_name, 1=guardian_phone, 2=emergency_contact
        if not self.family_data[0] or not self.family_data[2]:
            messagebox.showwarning("Incomplete", "Guardian Name and Emergency Contact are required.")
            return


        try:
            execute_query("UPDATE families SET locked_at = %s WHERE user_id = %s", (datetime.now(), self.user_id))
            messagebox.showinfo("Success", "Application submitted and locked!")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Submission failed: {e}")

if __name__ == "__main__":
    pass
