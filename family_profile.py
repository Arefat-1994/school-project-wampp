import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
from config import COLORS, FONTS

from utils import execute_query, center_window, generate_family_id
from PIL import Image, ImageTk
import shutil
import os
from datetime import datetime

class FamilyProfile:
    def __init__(self, user_id, family_id=None):
        self.user_id = user_id
        self.family_db_id = family_id
        self.family_code = None
        self.photo_path = None
        self.photo_label = None
        self.is_readonly = False
        self.is_locked = False
        self.all_entries = []
        
        self.window = tk.Toplevel()
        self.window.title("Family Profile")
        self.window.geometry("720x620")
        self.window.minsize(600, 500)
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 720, 620)
        
        self.create_ui()
        self.load_data()
        
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=50)
        header.pack(fill="x")
        tk.Label(header, text="👨‍👩‍👧 Family Profile", bg=COLORS['primary'], 
                fg=COLORS['white'], font=("Segoe UI", 14, "bold")).pack(pady=12)
        
        # Scrollable Content
        container = tk.Frame(self.window, bg=COLORS['background'])
        container.pack(fill="both", expand=True, padx=15, pady=10)
        
        canvas = tk.Canvas(container, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=COLORS['background'])
        
        self.scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mousewheel scroll with safety check
        
        # Mousewheel scroll with hover detection
        def on_mousewheel(event):
            try:
                if canvas.winfo_exists():
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except:
                pass

        def _bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", on_mousewheel)

        def _unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")

        # Bind to container and canvas to catch hover
        container.bind('<Enter>', _bind_mousewheel)
        container.bind('<Leave>', _unbind_mousewheel)

        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Photo Section (visible photo display)
        self.create_photo_section()
        
        # Form Sections
        self.create_guardian_section()
        self.create_father_section()
        self.create_mother_section()
        self.create_address_section()
        
        # Footer
        footer = tk.Frame(self.window, bg=COLORS['white'], height=50)
        footer.pack(fill="x", side="bottom")
        
        self.status_lbl = tk.Label(footer, text="", bg=COLORS['white'], font=("Segoe UI", 9))
        self.status_lbl.pack(side="right", padx=15)
        
        # View Info Button - shows all info in popup
        tk.Button(footer, text="👁️ View Info", bg=COLORS['info'], fg=COLORS['white'],
                 font=("Segoe UI", 10), width=10, command=self.view_all_info).pack(side="right", padx=5, pady=8)
        
        self.edit_btn = tk.Button(footer, text="✏️ Edit", bg=COLORS['warning'], fg='black',
                                 font=("Segoe UI", 10, "bold"), width=10, command=self.enable_editing)
        
        self.save_btn = tk.Button(footer, text="💾 Save", bg=COLORS['success'], fg=COLORS['white'],
                                 font=("Segoe UI", 10, "bold"), width=10, command=self.save_data)
        self.save_btn.pack(side="right", padx=5, pady=8)
        
        tk.Button(footer, text="Close", bg=COLORS['secondary'], fg=COLORS['white'],
                 font=("Segoe UI", 10), width=8, command=self.window.destroy).pack(side="left", padx=15, pady=8)

    def create_photo_section(self):
        frame = tk.Frame(self.scrollable_frame, bg=COLORS['white'], padx=15, pady=15, relief="groove", bd=1)
        frame.pack(fill="x", pady=5, padx=5)
        
        # Photo displayed prominently (larger size, always visible)
        self.photo_label = tk.Label(frame, text="📷 No Photo", bg='#e8e8e8', 
                                   width=18, height=9, relief="flat", font=("Segoe UI", 10))
        self.photo_label.pack(side="left", padx=10)
        
        info_frame = tk.Frame(frame, bg=COLORS['white'])
        info_frame.pack(side="left", padx=15, fill="y")
        
        tk.Label(info_frame, text="Family Photo", font=("Segoe UI", 11, "bold"), bg=COLORS['white']).pack(anchor="w")
        tk.Label(info_frame, text="Upload a clear photo for\nyour family profile.", 
                 font=("Segoe UI", 9), bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor="w", pady=5)
        
        self.upload_btn = tk.Button(info_frame, text="📤 Upload Photo", bg=COLORS['primary'], fg=COLORS['white'],
                                   font=("Segoe UI", 9), width=14, command=self.upload_photo)
        self.upload_btn.pack(anchor="w", pady=3)

    def upload_photo(self):
        if self.is_locked: return
        file_path = filedialog.askopenfilename(title="Select Photo", filetypes=[("Images", "*.png *.jpg *.jpeg")])
        if file_path:
            upload_dir = "uploads/family_photos"
            os.makedirs(upload_dir, exist_ok=True)
            filename = f"fam_{self.user_id}_{int(datetime.now().timestamp())}{os.path.splitext(file_path)[1]}"
            dest_path = os.path.join(upload_dir, filename)
            try:
                shutil.copy(file_path, dest_path)
                self.photo_path = dest_path
                self.display_photo(dest_path)
            except Exception as e:
                messagebox.showerror("Error", f"Upload failed: {e}")

    def display_photo(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((150, 150))
            photo = ImageTk.PhotoImage(img)
            self.photo_label.configure(image=photo, text="")
            self.photo_label.image = photo
        except:
            self.photo_label.configure(text="⚠️ Error")

    def view_all_info(self):
        """Display all family info in a popup window"""
        info_win = tk.Toplevel(self.window)
        info_win.title("Family Information")
        info_win.geometry("450x550")
        info_win.configure(bg=COLORS['white'])
        center_window(info_win, 450, 550)
        
        # Header
        tk.Label(info_win, text="📋 Complete Family Information", bg=COLORS['primary'], 
                fg=COLORS['white'], font=("Segoe UI", 12, "bold")).pack(fill="x", pady=12)
        
        content = tk.Frame(info_win, bg=COLORS['white'], padx=20, pady=15)
        content.pack(fill="both", expand=True)
        
        # Photo at top
        if self.photo_path and os.path.exists(self.photo_path):
            try:
                img = Image.open(self.photo_path)
                img.thumbnail((120, 120))
                photo = ImageTk.PhotoImage(img)
                lbl = tk.Label(content, image=photo, bg=COLORS['white'])
                lbl.image = photo
                lbl.pack(pady=10)
            except:
                pass
        
        # Info display
        info_frame = tk.Frame(content, bg=COLORS['white'])
        info_frame.pack(fill="both", expand=True)
        
        sections = [
            ("🛡️ GUARDIAN", [
                ("Name", self.guardian_name.get()),
                ("Relation", self.guardian_rel.get()),
                ("Phone", self.guardian_phone.get()),
                ("Email", self.guardian_email.get())
            ]),
            ("👨 FATHER", [
                ("Name", self.father_name.get()),
                ("Occupation", self.father_occ.get()),
                ("Phone", self.father_phone.get()),
                ("Email", self.father_email.get())
            ]),
            ("👩 MOTHER", [
                ("Name", self.mother_name.get()),
                ("Occupation", self.mother_occ.get()),
                ("Phone", self.mother_phone.get()),
                ("Email", self.mother_email.get())
            ]),
            ("📍 ADDRESS", [
                ("Address", self.address.get()),
                ("City", self.city.get()),
                ("Emergency", self.emergency.get())
            ])
        ]
        
        for sec_title, fields in sections:
            tk.Label(info_frame, text=sec_title, font=("Segoe UI", 10, "bold"), 
                    bg=COLORS['white'], fg=COLORS['primary']).pack(anchor="w", pady=(10, 3))
            for label, value in fields:
                row = tk.Frame(info_frame, bg=COLORS['white'])
                row.pack(fill="x", pady=1)
                tk.Label(row, text=f"{label}:", font=("Segoe UI", 9, "bold"), bg=COLORS['white'], width=12, anchor="w").pack(side="left")
                tk.Label(row, text=value or "—", font=("Segoe UI", 9), bg=COLORS['white']).pack(side="left")
        
        tk.Button(info_win, text="Close", bg=COLORS['secondary'], fg=COLORS['white'],
                 font=("Segoe UI", 10), width=10, command=info_win.destroy).pack(pady=15)

    def create_field_row(self, parent, label, attr, row):
        tk.Label(parent, text=label, bg=COLORS['white'], font=("Segoe UI", 9)).grid(row=row, column=0, sticky="w", pady=3)
        entry = ttk.Entry(parent, width=35)
        entry.grid(row=row, column=1, sticky="w", padx=10, pady=3)
        setattr(self, attr, entry)
        self.all_entries.append(entry)

    def create_guardian_section(self):
        frame = tk.LabelFrame(self.scrollable_frame, text="🛡️ Guardian", bg=COLORS['white'], 
                             font=("Segoe UI", 10, "bold"), padx=10, pady=8, fg="#16a085")
        frame.pack(fill="x", pady=5, padx=5)
        
        self.create_field_row(frame, "Name:*", "guardian_name", 0)
        self.create_field_row(frame, "Relation:*", "guardian_rel", 1)
        self.create_field_row(frame, "Phone:*", "guardian_phone", 2)
        self.create_field_row(frame, "Email:", "guardian_email", 3)

    def create_father_section(self):
        frame = tk.LabelFrame(self.scrollable_frame, text="👨 Father", bg=COLORS['white'], 
                             font=("Segoe UI", 10, "bold"), padx=10, pady=8, fg="#2c3e50")
        frame.pack(fill="x", pady=5, padx=5)
        
        self.create_field_row(frame, "Name:", "father_name", 0)
        self.create_field_row(frame, "Occupation:", "father_occ", 1)
        self.create_field_row(frame, "Phone:", "father_phone", 2)
        self.create_field_row(frame, "Email:", "father_email", 3)

    def create_mother_section(self):
        frame = tk.LabelFrame(self.scrollable_frame, text="👩 Mother", bg=COLORS['white'], 
                             font=("Segoe UI", 10, "bold"), padx=10, pady=8, fg="#c0392b")
        frame.pack(fill="x", pady=5, padx=5)
        
        self.create_field_row(frame, "Name:", "mother_name", 0)
        self.create_field_row(frame, "Occupation:", "mother_occ", 1)
        self.create_field_row(frame, "Phone:", "mother_phone", 2)
        self.create_field_row(frame, "Email:", "mother_email", 3)

    def create_address_section(self):
        frame = tk.LabelFrame(self.scrollable_frame, text="📍 Address & Emergency", bg=COLORS['white'], 
                             font=("Segoe UI", 10, "bold"), padx=10, pady=8, fg="#8e44ad")
        frame.pack(fill="x", pady=5, padx=5)
        
        self.create_field_row(frame, "Address:*", "address", 0)
        self.create_field_row(frame, "City:", "city", 1)
        self.create_field_row(frame, "Emergency:*", "emergency", 2)

    def set_readonly(self, readonly=True):
        self.is_readonly = readonly
        state = 'disabled' if readonly else 'normal'
        for entry in self.all_entries: 
            entry.configure(state=state)
        self.upload_btn.configure(state=state)
        
        if self.is_locked:
            self.save_btn.pack_forget()
            self.edit_btn.pack_forget()
            self.status_lbl.configure(text="🔒 Locked", fg=COLORS['danger'])
        elif readonly:
            self.save_btn.pack_forget()
            self.edit_btn.pack(side="right", padx=5, pady=8)
            self.status_lbl.configure(text="View Mode", fg=COLORS['text_light'])
        else:
            self.edit_btn.pack_forget()
            self.save_btn.pack(side="right", padx=5, pady=8)
            self.status_lbl.configure(text="Editing", fg=COLORS['info'])

    def enable_editing(self):
        if self.is_locked:
            messagebox.showwarning("Locked", "Profile is locked.")
            return
        self.set_readonly(False)

    def load_data(self):
        query = "SELECT * FROM families WHERE user_id = %s"
        data = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
        if data:
            self.family_db_id = data[0]
            cols = execute_query("SHOW COLUMNS FROM families", fetch=True)
            col_names = [c[0] for c in cols]
            
            mapping = {
                'father_name': self.father_name, 'father_occupation': self.father_occ, 
                'father_phone': self.father_phone, 'father_email': self.father_email,
                'mother_name': self.mother_name, 'mother_occupation': self.mother_occ, 
                'mother_phone': self.mother_phone, 'mother_email': self.mother_email,
                'guardian_name': self.guardian_name, 'guardian_relation': self.guardian_rel, 
                'guardian_phone': self.guardian_phone, 'guardian_email': self.guardian_email,
                'address': self.address, 'city': self.city, 'emergency_contact': self.emergency
            }
            
            for attr, widget in mapping.items():
                if attr in col_names:
                    idx = col_names.index(attr)
                    widget.delete(0, tk.END)
                    widget.insert(0, data[idx] or "")
            
            if 'photo_path' in col_names:
                idx = col_names.index('photo_path')
                self.photo_path = data[idx]
                if self.photo_path and os.path.exists(self.photo_path):
                    self.display_photo(self.photo_path)
            
            if 'locked_at' in col_names:
                idx = col_names.index('locked_at')
                if data[idx]: 
                    self.is_locked = True
            
            self.set_readonly(True)

    def save_data(self):
        if self.is_locked: return
        if not self.guardian_name.get() or not self.guardian_rel.get():
            messagebox.showwarning("Required", "Guardian Name and Relationship are required.")
            return

        params = (
            self.father_name.get(), self.father_occ.get(), self.father_phone.get(), self.father_email.get(),
            self.mother_name.get(), self.mother_occ.get(), self.mother_phone.get(), self.mother_email.get(),
            self.guardian_name.get(), self.guardian_rel.get(), self.guardian_phone.get(), self.guardian_email.get(),
            self.address.get(), self.city.get(), self.emergency.get(), self.photo_path
        )
        
        try:
            if self.family_db_id:
                query = """
                    UPDATE families SET 
                    father_name=%s, father_occupation=%s, father_phone=%s, father_email=%s,
                    mother_name=%s, mother_occupation=%s, mother_phone=%s, mother_email=%s,
                    guardian_name=%s, guardian_relation=%s, guardian_phone=%s, guardian_email=%s,
                    address=%s, city=%s, emergency_contact=%s, photo_path=%s
                    WHERE id=%s
                """
                execute_query(query, params + (self.family_db_id,))
            else:
                self.family_code = generate_family_id()
                query = """
                    INSERT INTO families (
                        user_id, family_id, father_name, father_occupation, father_phone, father_email,
                        mother_name, mother_occupation, mother_phone, mother_email,
                        guardian_name, guardian_relation, guardian_phone, guardian_email,
                        address, city, emergency_contact, photo_path
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                self.family_db_id = execute_query(query, (self.user_id, self.family_code) + params)
            
            # --- LINKING CHECK & ANNOUNCEMENT ---
            g_name = self.guardian_name.get()
            g_phone = self.guardian_phone.get()
            linked_msg = ""
            
            if g_name and g_phone:
                # Normalize phone for robust check (remove spaces, dashes, etc.)
                clean_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(g_phone))
                
                # Check for linked students using the same robust logic as the dashboard
                check_query = """
                    SELECT COUNT(*) FROM applications 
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
                params_check = (g_name, g_name, g_name, 
                               clean_phone, clean_phone, clean_phone, clean_phone)
                result = execute_query(check_query, params_check, fetch=True, fetch_one=True)

                count = result[0] if result else 0
                
                if count > 0:
                    linked_msg = f"\n\n🔗 Found {count} linked student(s)!"
                else:
                    linked_msg = "\n\n⚠️ No students found matching this name/phone. Please check if your child's application has the exact same Guardian Name and Phone."

            messagebox.showinfo("Saved", f"Profile saved successfully!{linked_msg}")
            self.set_readonly(True)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")


if __name__ == "__main__":
    pass
