"""
Student Application Form
Three-section form: Student Info, Parent Info, Documents
Includes agreement/lock mechanism
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from config import COLORS, FONTS, WINDOW_SIZES, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_DOCUMENT_EXTENSIONS
from utils import (execute_query, upload_file, load_image_for_display, 
                   validate_email, validate_phone, generate_student_id, center_window,
                   get_user_by_id, create_user, generate_registration_pdf)
from datetime import datetime
try:
    from tkcalendar import DateEntry
except Exception:
    DateEntry = None
import os
import calendar


class StudentApplication:
    def __init__(self, user_id, student_id=None, application_id=None):
        self.user_id = user_id
        self.student_id = student_id
        # allow explicitly opening by application id when admin/viewing
        self.application_id = application_id
        self.is_locked = False
        self.view_only = False
        self.application_id = None
        self.canvas = None
        # per-user scroll position file
        self.scroll_file = os.path.join(os.path.dirname(__file__), f".app_scroll_{self.user_id}.pos")
        
        # Create window
        self.window = tk.Toplevel()
        self.window.title("Student Application Form")
        self.window.geometry("1000x700")
        self.window.configure(bg=COLORS['background'])
        center_window(self.window, 1000, 700)
        
        # File paths
        self.photo_path = tk.StringVar(value="No file selected")
        self.id_path = tk.StringVar(value="No file selected")
        self.transcript_path = tk.StringVar(value="No file selected")
        self.certificate_path = tk.StringVar(value="No file selected")
        self.father_photo_path = tk.StringVar(value="No file selected")
        self.mother_photo_path = tk.StringVar(value="No file selected")
        self.grade_certificate_path = tk.StringVar(value="No file selected")

        # Other fields
        self.age_var = tk.StringVar(value="")
        self.grade_var = tk.StringVar(value="")
        
        # Check if application exists
        self.load_existing_application()
        
        self.create_ui()

    def load_existing_application(self):
        """Load existing application if it exists"""
        # Try to find existing application by student_id (external code) first,
        # otherwise find the most recent application for this user_id.
        try:
            # If an explicit application_id was provided, load that
            if self.application_id:
                res = execute_query("SELECT id, is_locked, student_id FROM applications WHERE id=%s", (self.application_id,), fetch=True, fetch_one=True)
                if res:
                    self.application_id = res[0]
                    self.is_locked = bool(res[1])
                    try:
                        if res[2]:
                            self.student_id = res[2]
                    except Exception:
                        pass
                    self.view_only = True
                    return

            # Otherwise try to find by student_id (if provided)
            if self.student_id:
                query = "SELECT id, is_locked FROM applications WHERE student_id = %s"
                result = execute_query(query, (self.student_id,), fetch=True, fetch_one=True)
                if result:
                    self.application_id = result[0]
                    self.is_locked = bool(result[1])
                    self.view_only = True
                    return

            # Fallback: most recent application for this user
            query = "SELECT id, is_locked, student_id FROM applications WHERE user_id = %s ORDER BY id DESC LIMIT 1"
            result = execute_query(query, (self.user_id,), fetch=True, fetch_one=True)
            if result:
                self.application_id = result[0]
                self.is_locked = bool(result[1])
                try:
                    if result[2]:
                        self.student_id = result[2]
                except Exception:
                    pass
                self.view_only = True
        except Exception:
            pass

    def save_pdf(self):
        """Generate and save registration slip as PDF"""
        if not self.application_id:
            messagebox.showwarning("Save First", "Please save or submit the application before generating the PDF.")
            return

        # gather data from current inputs
        data = {
            'student_id': self.student_id if self.student_id else "Pending",
            'first_name': self.first_name_entry.get(),
            'last_name': self.last_name_entry.get(),
            'grade': self.grade_var.get(),
            'gender': self.gender_combo.get(),
            'dob': self.get_dob_value(),
            'father_name': self.father_name_entry.get(),
            'father_phone': self.father_phone_entry.get(),
            'mother_name': self.mother_name_entry.get(),
            'mother_phone': self.mother_phone_entry.get()
        }
        
        filename = f"Registration_Slip_{data['first_name']}_{data['last_name']}.pdf"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=filename,
            title="Save Registration Slip"
        )
        
        if file_path:
            if generate_registration_pdf(data, file_path):
                messagebox.showinfo("Success", "Registration Slip saved successfully!")
                # Open it?
                try:
                    os.startfile(file_path)
                except:
                    pass

    def create_ui(self):
        """Create the application form UI"""
        # Header
        header = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="Student Application Form",
            bg=COLORS['primary'],
            fg=COLORS['white'],
            font=FONTS['header']
        ).pack(side="left", padx=20, pady=15)
        
        # Close button
        tk.Button(
            header,
            text="Close",
            bg=COLORS['danger'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.on_close,
            width=10
        ).pack(side="right", padx=20)


        
        # ===== BOTTOM BUTTONS =====
        bottom_frame = tk.Frame(self.window, bg=COLORS['background'])
        bottom_frame.pack(side="bottom", fill="x", padx=20, pady=10)
        
        # Save button
        self.save_btn = tk.Button(
            bottom_frame,
            text="Save Draft",
            bg=COLORS['info'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.save_application,
            width=15
        )
        self.save_btn.pack(side="left", padx=10)
        
        # Agreement button
        self.agreement_btn = tk.Button(
            bottom_frame,
            text="I Agree - Submit & Lock",
            bg=COLORS['success'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.submit_and_lock,
            width=20
        )
        self.agreement_btn.pack(side="right", padx=10)
        # User controls: View / Edit / Delete
        self.view_btn = tk.Button(
            bottom_frame,
            text="View",
            bg=COLORS['secondary'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.view_application,
            width=10
        )
        self.view_btn.pack(side="left", padx=5)

        self.edit_btn = tk.Button(
            bottom_frame,
            text="Edit",
            bg=COLORS['warning'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.edit_application,
            width=10
        )
        self.edit_btn.pack(side="left", padx=5)

        self.delete_btn = tk.Button(
            bottom_frame,
            text="Delete",
            bg=COLORS['danger'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.delete_application,
            width=10
        )
        self.delete_btn.pack(side="left", padx=5)

        # Print / PDF Button
        self.pdf_btn = tk.Button(
            bottom_frame,
            text="🖨 Save to PDF",
            bg=COLORS['secondary'],
            fg=COLORS['white'],
            font=FONTS['bold'],
            command=self.save_pdf,
            width=15
        )
        self.pdf_btn.pack(side="right", padx=10)
        
        # Lock status label
        if self.is_locked:
            tk.Label(
                bottom_frame,
                text="⚠ Application is LOCKED - No edits allowed",
                bg=COLORS['background'],
                fg=COLORS['danger'],
                font=FONTS['bold']
            ).pack(side="right", padx=20)
            
            # Disable all inputs
            self.disable_all_inputs()
        # If opened by an admin and this is an existing application, show Approve/Reject
        try:
            user = get_user_by_id(self.user_id)
            is_admin = user and len(user) > 3 and user[3] == 'admin'
        except Exception:
            is_admin = False

        if is_admin and self.application_id:
            try:
                stat = execute_query("SELECT application_status FROM applications WHERE id=%s", (self.application_id,), fetch=True, fetch_one=True)
                status_val = stat[0] if stat else None
            except Exception:
                status_val = None

            if status_val in (None, 'Submitted', 'Under Review', 'Pending'):
                tk.Button(bottom_frame, text="Approve", bg=COLORS['success'], fg=COLORS['white'],
                         font=FONTS['bold'], command=self.admin_approve, width=12).pack(side='left', padx=5)
                tk.Button(bottom_frame, text="Reject", bg=COLORS['danger'], fg=COLORS['white'],
                         font=FONTS['bold'], command=self.admin_reject, width=12).pack(side='left', padx=5)

        # Main content with scrollbar
        main_frame = tk.Frame(self.window, bg=COLORS['background'])
        main_frame.pack(side="top", fill="both", expand=True, padx=20, pady=10)
        
        self.canvas = tk.Canvas(main_frame, bg=COLORS['background'])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.canvas.yview)
        scrollable_frame = tk.Frame(self.canvas, bg=COLORS['background'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.scrollable_window_id = self.canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Ensure frame expands to fit canvas width
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.scrollable_window_id, width=e.width))

        # Mouse Wheel Support - Safe Hover Binding
        def _bind_mouse(e):
            self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
            self.canvas.bind_all("<Button-4>", self._on_mouse_wheel)
            self.canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        def _unbind_mouse(e):
            self.canvas.unbind_all("<MouseWheel>")
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")

        self.canvas.bind("<Enter>", _bind_mouse)
        self.canvas.bind("<Leave>", _unbind_mouse)

        # Try restore last scroll position for this user
        try:
            if os.path.exists(self.scroll_file):
                with open(self.scroll_file, 'r') as sf:
                    raw = sf.read().strip()
                    if raw:
                        pos = float(raw)
                        # schedule after render
                        self.window.after(150, lambda p=pos: self.canvas.yview_moveto(p))
        except Exception:
            pass
        
        # ===== SECTION 1: STUDENT INFORMATION =====
        section1 = tk.LabelFrame(
            scrollable_frame,
            text="Section 1: Student Information",
            bg=COLORS['background'],
            font=FONTS['subheader'],
            fg=COLORS['primary']
        )
        section1.pack(fill="x", padx=10, pady=10)
        
        # Create grid for student info
        row = 0
        
        # First Name
        tk.Label(section1, text="First Name:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.first_name_entry = ttk.Entry(section1, width=30)
        self.first_name_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        # Last Name
        tk.Label(section1, text="Last Name:*", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.last_name_entry = ttk.Entry(section1, width=30)
        self.last_name_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Date of Birth
        tk.Label(section1, text="Date of Birth:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        # Date of Birth: use tkcalendar.DateEntry if available, otherwise fallback to text entry (YYYY-MM-DD)
        # create a frame to hold dob widget and optional picker button
        dob_frame = tk.Frame(section1, bg=COLORS['background'])
        dob_frame.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        if DateEntry:
            self.dob_entry = DateEntry(dob_frame, width=27, background=COLORS['primary'], 
                                        foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
            self.dob_entry.pack(side='left', fill='x', expand=True)
            # Bind date change to update age and grade options
            self.dob_entry.bind("<<DateEntrySelected>>", lambda e: self.update_age_and_grade())
        else:
            self.dob_entry = ttk.Entry(dob_frame, width=27)
            self.dob_entry.insert(0, "YYYY-MM-DD")
            self.dob_entry.pack(side='left', fill='x', expand=True)
            # Update age when user leaves the field
            self.dob_entry.bind("<FocusOut>", lambda e: self.update_age_and_grade())
            # Add small picker button that opens a simple calendar popup
            picker_btn = ttk.Button(dob_frame, text='📅', width=3, command=self.show_calendar_popup)
            picker_btn.pack(side='left', padx=(5,0))

        # Age (auto-calculated)
        tk.Label(section1, text="Age:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.age_entry = ttk.Entry(section1, textvariable=self.age_var, width=10, state='readonly')
        self.age_entry.grid(row=row, column=3, sticky="w", padx=10, pady=5)
        
        # Gender
        row += 1
        tk.Label(section1, text="Gender:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.gender_combo = ttk.Combobox(section1, values=["Male", "Female", "Other"], state="readonly", width=28)
        self.gender_combo.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Email
        tk.Label(section1, text="Email:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.email_entry = ttk.Entry(section1, width=30)
        self.email_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        # Phone
        tk.Label(section1, text="Phone:*", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.phone_entry = ttk.Entry(section1, width=30)
        self.phone_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Nationality
        tk.Label(section1, text="Nationality:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.nationality_entry = ttk.Entry(section1, width=30)
        self.nationality_entry.insert(0, "Ethiopian")
        self.nationality_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Address
        tk.Label(section1, text="Address:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.address_entry = ttk.Entry(section1, width=30)
        self.address_entry.grid(row=row, column=1, columnspan=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        # City, State, Postal Code
        tk.Label(section1, text="City:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.city_entry = ttk.Entry(section1, width=30)
        self.city_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section1, text="State/Region:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.state_entry = ttk.Entry(section1, width=30)
        self.state_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        tk.Label(section1, text="Postal Code:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.postal_entry = ttk.Entry(section1, width=30)
        self.postal_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        # Student Photo upload
        tk.Label(section1, text="Student Photo:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        photo_frame = tk.Frame(section1, bg=COLORS['background'])
        photo_frame.grid(row=row, column=3, sticky="w", padx=10, pady=5)
        tk.Label(photo_frame, textvariable=self.photo_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(photo_frame, text="View", command=lambda: self.open_file(self.photo_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section1, text="Upload Photo", command=lambda: self.upload_document('photo')).grid(row=row, column=4, padx=10, pady=5)

        # ID Card upload (added)
        tk.Label(section1, text="ID Card:", bg=COLORS['background']).grid(row=row, column=5, sticky="w", padx=10, pady=5)
        id_frame = tk.Frame(section1, bg=COLORS['background'])
        id_frame.grid(row=row, column=6, sticky="w", padx=10, pady=5)
        tk.Label(id_frame, textvariable=self.id_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(id_frame, text="View", command=lambda: self.open_file(self.id_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section1, text="Upload ID", command=lambda: self.upload_document('id')).grid(row=row, column=7, padx=10, pady=5)
        
        section1.columnconfigure(1, weight=1, minsize=150)
        section1.columnconfigure(3, weight=1, minsize=150)
        
        # ===== SECTION 2: PARENT/GUARDIAN INFORMATION =====
        section2 = tk.LabelFrame(
            scrollable_frame,
            text="Section 2: Parent/Guardian Information",
            bg=COLORS['background'],
            font=FONTS['subheader'],
            fg=COLORS['primary']
        )
        section2.pack(fill="x", padx=10, pady=10)
        
        row = 0
        
        # Father Information
        tk.Label(section2, text="Father's Name:", bg=COLORS['background'], font=FONTS['bold']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.father_name_entry = ttk.Entry(section2, width=30)
        self.father_name_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Occupation:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.father_occupation_entry = ttk.Entry(section2, width=30)
        self.father_occupation_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        tk.Label(section2, text="Phone:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.father_phone_entry = ttk.Entry(section2, width=30)
        self.father_phone_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Email:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.father_email_entry = ttk.Entry(section2, width=30)
        self.father_email_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Mother Information
        tk.Label(section2, text="Mother's Name:", bg=COLORS['background'], font=FONTS['bold']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.mother_name_entry = ttk.Entry(section2, width=30)
        self.mother_name_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Occupation:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.mother_occupation_entry = ttk.Entry(section2, width=30)
        self.mother_occupation_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        tk.Label(section2, text="Phone:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.mother_phone_entry = ttk.Entry(section2, width=30)
        self.mother_phone_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Email:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.mother_email_entry = ttk.Entry(section2, width=30)
        self.mother_email_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Guardian Information
        tk.Label(section2, text="Guardian's Name:", bg=COLORS['background'], font=FONTS['bold']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.guardian_name_entry = ttk.Entry(section2, width=30)
        self.guardian_name_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Relation:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.guardian_relation_entry = ttk.Entry(section2, width=30)
        self.guardian_relation_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        row += 1
        
        tk.Label(section2, text="Phone:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.guardian_phone_entry = ttk.Entry(section2, width=30)
        self.guardian_phone_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        
        tk.Label(section2, text="Email:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.guardian_email_entry = ttk.Entry(section2, width=30)
        self.guardian_email_entry.grid(row=row, column=3, sticky="ew", padx=10, pady=5)
        # Father/Mother photos upload
        row += 1
        tk.Label(section2, text="Father Photo:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        father_frame = tk.Frame(section2, bg=COLORS['background'])
        father_frame.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        tk.Label(father_frame, textvariable=self.father_photo_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(father_frame, text="View", command=lambda: self.open_file(self.father_photo_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section2, text="Upload Father Photo", command=lambda: self.upload_document('father_photo')).grid(row=row, column=2, padx=10, pady=5)
        
        tk.Label(section2, text="Mother Photo:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        mother_frame = tk.Frame(section2, bg=COLORS['background'])
        mother_frame.grid(row=row, column=3, sticky="w", padx=10, pady=5)
        tk.Label(mother_frame, textvariable=self.mother_photo_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(mother_frame, text="View", command=lambda: self.open_file(self.mother_photo_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section2, text="Upload Mother Photo", command=lambda: self.upload_document('mother_photo')).grid(row=row, column=4, padx=10, pady=5)
        
        section2.columnconfigure(1, weight=1, minsize=150)
        section2.columnconfigure(3, weight=1, minsize=150)
        
        # ===== SECTION 3: EDUCATION =====
        section3 = tk.LabelFrame(
            scrollable_frame,
            text="Section 3: Educational Details",
            bg=COLORS['background'],
            font=FONTS['subheader'],
            fg=COLORS['primary']
        )
        section3.pack(fill="x", padx=10, pady=10)
        
        row = 0
        
        # Education controls: age, grade selection and grade certificate
        row = 0
        tk.Label(section3, text="Calculated Age:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        ttk.Entry(section3, textvariable=self.age_var, width=10, state='readonly').grid(row=row, column=1, sticky="w", padx=10, pady=5)
        tk.Label(section3, text="Select Grade:", bg=COLORS['background']).grid(row=row, column=2, sticky="w", padx=10, pady=5)
        self.grade_combo = ttk.Combobox(section3, textvariable=self.grade_var, state='readonly', width=25)
        self.grade_combo.grid(row=row, column=3, sticky="w", padx=10, pady=5)
        grade_frame = tk.Frame(section3, bg=COLORS['background'])
        grade_frame.grid(row=row, column=4, sticky="w", padx=10, pady=5)
        tk.Label(grade_frame, textvariable=self.grade_certificate_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(grade_frame, text="View", command=lambda: self.open_file(self.grade_certificate_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section3, text="Upload Grade Certificate", command=lambda: self.upload_document('grade_certificate')).grid(row=row, column=5, padx=10, pady=5)
        row += 1

        # ===== SECTION 4: REQUIRED DOCUMENTS =====
        section4 = tk.LabelFrame(
            scrollable_frame,
            text="Section 4: Required Documents",
            bg=COLORS['background'],
            font=FONTS['subheader'],
            fg=COLORS['primary']
        )
        section4.pack(fill="x", padx=10, pady=10)
        row = 0

        # ID Card
        tk.Label(section4, text="ID Card:*", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        id_frame2 = tk.Frame(section4, bg=COLORS['background'])
        id_frame2.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        tk.Label(id_frame2, textvariable=self.id_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(id_frame2, text="View", command=lambda: self.open_file(self.id_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section4, text="Upload ID", command=lambda: self.upload_document('id')).grid(row=row, column=2, padx=10, pady=5)
        row += 1

        # Transcript
        tk.Label(section4, text="Transcript:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        trans_frame = tk.Frame(section4, bg=COLORS['background'])
        trans_frame.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        tk.Label(trans_frame, textvariable=self.transcript_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(trans_frame, text="View", command=lambda: self.open_file(self.transcript_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section4, text="Upload Transcript", command=lambda: self.upload_document('transcript')).grid(row=row, column=2, padx=10, pady=5)
        row += 1

        # Certificate
        tk.Label(section4, text="Certificate:", bg=COLORS['background']).grid(row=row, column=0, sticky="w", padx=10, pady=5)
        cert_frame = tk.Frame(section4, bg=COLORS['background'])
        cert_frame.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        tk.Label(cert_frame, textvariable=self.certificate_path, bg=COLORS['background'], fg=COLORS['text_light']).pack(side='left')
        ttk.Button(cert_frame, text="View", command=lambda: self.open_file(self.certificate_path.get())).pack(side='left', padx=(5,0))
        ttk.Button(section4, text="Upload Certificate", command=lambda: self.upload_document('certificate')).grid(row=row, column=2, padx=10, pady=5)
        row += 1

        # ===== SECTION 5 REMOVED (Not in schema) =====

        

        
        # Load existing data if available
        self.load_application_data()
    
    def upload_document(self, doc_type):
        """Upload a document"""
        if self.is_locked:
            messagebox.showwarning("Locked", "Application is locked. Cannot upload documents.")
            return
        
        if doc_type in ['photo', 'id']:
            allowed = ALLOWED_IMAGE_EXTENSIONS
            title = "Select Image"
        else:
            allowed = ALLOWED_DOCUMENT_EXTENSIONS | ALLOWED_IMAGE_EXTENSIONS
            title = "Select Document"
        
        file_path = filedialog.askopenfilename(
            title=title,
            filetypes=[("Allowed Files", " ".join(f"*{ext}" for ext in allowed)), ("All Files", "*.*")]
        )
        
        if file_path:
            if doc_type == 'photo':
                self.photo_path.set(file_path)
                # enable view button by keeping path updated; view button reads StringVar
            elif doc_type == 'father_photo':
                self.father_photo_path.set(file_path)
            elif doc_type == 'mother_photo':
                self.mother_photo_path.set(file_path)
            elif doc_type == 'id':
                self.id_path.set(file_path)
            elif doc_type == 'transcript':
                self.transcript_path.set(file_path)
            elif doc_type == 'certificate':
                self.certificate_path.set(file_path)
            elif doc_type == 'grade_certificate':
                self.grade_certificate_path.set(file_path)

            # if we just selected a local file, allow clicking view immediately
            # (open_file will resolve absolute/relative paths)

    def open_file(self, path):
        """Open a file path (absolute or relative to project)."""
        if not path or path == "No file selected":
            messagebox.showwarning("No File", "No file selected to view.")
            return

        # Try absolute path first
        if os.path.isabs(path) and os.path.exists(path):
            try:
                os.startfile(path)
                return
            except Exception as e:
                messagebox.showerror("Open Error", f"Cannot open file:\n{e}")
                return

        # Try relative upload path
        rel_path = os.path.join(os.path.dirname(__file__), path)
        if os.path.exists(rel_path):
            try:
                os.startfile(rel_path)
                return
            except Exception as e:
                messagebox.showerror("Open Error", f"Cannot open file:\n{e}")
                return

        messagebox.showerror("File Not Found", f"File not found:\n{path}")
    
    def get_dob_value(self):
        """Get date of birth value from either DateEntry or standard Entry widget"""
        if DateEntry and hasattr(self.dob_entry, 'get_date'):
            return self.dob_entry.get_date()
        else:
            # Fallback for standard Entry - get string value
            dob_str = self.dob_entry.get()
            if dob_str and dob_str != "YYYY-MM-DD":
                try:
                    return datetime.strptime(dob_str, "%Y-%m-%d").date()
                except ValueError:
                    return None
            return None
    
    def save_application(self):
        """Save application as draft"""
        if self.is_locked:
            messagebox.showwarning("Locked", "Application is locked. Cannot make changes.")
            return
        
        # Validate required fields
        if not self.first_name_entry.get() or not self.last_name_entry.get():
            messagebox.showwarning("Required Fields", "Please fill in at least First Name and Last Name.")
            return
        
        # Validate email if provided
        if self.email_entry.get() and not validate_email(self.email_entry.get()):
            messagebox.showwarning("Invalid Email", "Please enter a valid email address.")
            return
        
        try:
            # Prepare a stable student identifier (student_id code) for new applications
            if not self.student_id:
                self.student_id = generate_student_id()
            student_id_code = self.student_id

            # Save/update application
            if self.application_id:
                query = """
                    UPDATE applications SET
                    first_name=%s, last_name=%s, date_of_birth=%s, gender=%s, nationality=%s,
                    email=%s, phone=%s, address=%s, city=%s, state=%s, postal_code=%s,
                    father_name=%s, father_occupation=%s, father_phone=%s, father_email=%s,
                    mother_name=%s, mother_occupation=%s, mother_phone=%s, mother_email=%s,
                    guardian_name=%s, guardian_relation=%s, guardian_phone=%s, guardian_email=%s
                    WHERE id=%s
                """
                # Get the date value properly based on widget type
                dob_val = self.get_dob_value()
                params = (
                    self.first_name_entry.get(), self.last_name_entry.get(), dob_val,
                    self.gender_combo.get(), self.nationality_entry.get(), self.email_entry.get(),
                    self.phone_entry.get(), self.address_entry.get(), self.city_entry.get(),
                    self.state_entry.get(), self.postal_entry.get(),
                    self.father_name_entry.get(), self.father_occupation_entry.get(),
                    self.father_phone_entry.get(), self.father_email_entry.get(),
                    self.mother_name_entry.get(), self.mother_occupation_entry.get(),
                    self.mother_phone_entry.get(), self.mother_email_entry.get(),
                    self.guardian_name_entry.get(), self.guardian_relation_entry.get(),
                    self.guardian_phone_entry.get(), self.guardian_email_entry.get(),
                    self.application_id
                )
                execute_query(query, params)
                # Save emergency contact and education fields into applications table
                update_extra = """
                    UPDATE applications SET selected_grade=%s
                    WHERE id=%s
                """
                try:
                    execute_query(update_extra, (
                        self.grade_var.get(), self.application_id
                    ))
                except Exception:
                    # If the DB doesn't have these columns, ignore and proceed
                    pass
                except Exception:
                    # If the DB doesn't have these columns, ignore and proceed
                    pass
            else:
                # Dynamically insert only the columns that exist in the applications table
                try:
                    cols_info = execute_query("SHOW COLUMNS FROM applications", fetch=True)
                    existing_cols = [c[0] for c in cols_info] if cols_info else []
                except Exception:
                    existing_cols = []

                base_cols = [
                    'student_id', 'first_name', 'last_name', 'date_of_birth', 'gender', 'nationality',
                    'email', 'phone', 'address', 'city', 'state', 'postal_code',
                    'father_name', 'father_occupation', 'father_phone', 'father_email',
                    'mother_name', 'mother_occupation', 'mother_phone', 'mother_email',
                    'guardian_name', 'guardian_relation', 'guardian_phone', 'guardian_email'
                ]

                extra_cols = []
                if 'selected_grade' in existing_cols:
                    extra_cols += ['selected_grade']

                all_cols = base_cols + extra_cols
                cols_sql = ', '.join(all_cols)
                placeholders = ', '.join(['%s'] * len(all_cols))
                query = f"INSERT INTO applications ({cols_sql}) VALUES ({placeholders})"

                params = [
                    student_id_code, self.first_name_entry.get(), self.last_name_entry.get(),
                    self.get_dob_value(), self.gender_combo.get(), self.nationality_entry.get(),
                    self.email_entry.get(), self.phone_entry.get(), self.address_entry.get(),
                    self.city_entry.get(), self.state_entry.get(), self.postal_entry.get(),
                    self.father_name_entry.get(), self.father_occupation_entry.get(),
                    self.father_phone_entry.get(), self.father_email_entry.get(),
                    self.mother_name_entry.get(), self.mother_occupation_entry.get(),
                    self.mother_phone_entry.get(), self.mother_email_entry.get(),
                    self.guardian_name_entry.get(), self.guardian_relation_entry.get(),
                    self.guardian_phone_entry.get(), self.guardian_email_entry.get()
                ]

                if 'selected_grade' in existing_cols:
                    params += [self.grade_var.get()]

                # ensure user_id column is added when present in DB
                if 'user_id' in existing_cols:
                    all_cols = ['user_id'] + all_cols
                    params = [self.user_id] + params

                # Build the final query with correct columns and placeholders
                cols_sql = ', '.join(all_cols)
                placeholders = ', '.join(['%s'] * len(all_cols))
                query = f"INSERT INTO applications ({cols_sql}) VALUES ({placeholders})"

                self.application_id = execute_query(query, tuple(params))
            
            # Upload documents
            self.save_documents()
            
            messagebox.showinfo("Success", "Application saved as draft successfully!")
            # After saving a draft, open in view-only mode until user clicks Edit
            self.view_only = True
            self.disable_all_inputs()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save application:\n{e}")
    
    def submit_and_lock(self):
        """Submit application and lock it"""
        if self.is_locked:
            messagebox.showinfo("Already Locked", "Application is already locked.")
            return
        
        # Validate critical fields
        if not all([self.first_name_entry.get(), self.last_name_entry.get(), 
                   self.email_entry.get(), self.phone_entry.get()]):
            messagebox.showwarning("Required Fields", "Please fill in all required fields marked with *")
            return
        
        if self.photo_path.get() == "No file selected" or self.id_path.get() == "No file selected":
            messagebox.showwarning("Required Documents", "Please upload Photo and ID Card.")
            return
        
        # Confirm
        if not messagebox.askyesno("Confirm Submission", 
                                   "Once you submit and agree, you CANNOT edit your application.\n\nAre you sure you want to proceed?"):
            return
        
        # Save first
        self.save_application()
        
        try:
            # Check which semester is OPEN
            from config import ACADEMIC_YEAR
            q = "SELECT semester FROM registration_settings WHERE academic_year = %s AND registration_status = 'OPEN' ORDER BY semester DESC"
            open_settings = execute_query(q, (ACADEMIC_YEAR,), fetch=True)
            open_sem = open_settings[0][0] if open_settings else '1'
            db_sem = 'I' if open_sem == '1' else 'II'

            # Create/Update registration record
            reg_check = execute_query("SELECT id FROM student_registrations WHERE student_id = %s AND academic_year = %s AND semester = %s", (self.student_id, ACADEMIC_YEAR, db_sem), fetch=True)
            
            if not reg_check:
                reg_query = """
                    INSERT INTO student_registrations (student_id, first_name, last_name, gender, grade_level, academic_year, semester, registration_status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'Registered')
                """
                # Note: uses gender_combo and grade_var for registration
                execute_query(reg_query, (self.student_id, self.first_name_entry.get(), self.last_name_entry.get(), self.gender_combo.get(), self.grade_var.get(), ACADEMIC_YEAR, db_sem))

            # Lock the application
            execute_query("UPDATE applications SET is_locked=TRUE, locked_at=CURRENT_TIMESTAMP, application_status='Submitted', submitted_at=CURRENT_TIMESTAMP WHERE id=%s", (self.application_id,))
            
            self.is_locked = True
            self.disable_all_inputs()
            
            messagebox.showinfo("Success", f"Registration for Semester {open_sem} submitted successfully!")
            
            # Offer slip download
            if messagebox.askyesno("Slip", "Generate Registration Slip?"):
                self.save_pdf(semester=open_sem)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to finalize registration: {e}")

    def save_pdf(self, semester='1'):
        """Generate and save registration slip as PDF"""
        from config import ACADEMIC_YEAR
        data = {
            'student_id': self.student_id,
            'name': f"{self.first_name_entry.get()} {self.last_name_entry.get()}",
            'grade': self.grade_var.get(),
            'academic_year': ACADEMIC_YEAR,
            'semester': 'I' if semester == '1' else 'II',
            'date': datetime.now().strftime("%Y-%m-%d")
        }
        filename = f"Registration_Slip_{self.student_id}_Sem{semester}.pdf"
        if generate_registration_pdf(data, filename):
            messagebox.showinfo("Success", f"Slip generated: {filename}")
    
    def save_documents(self):
        """Save uploaded documents directly to the applications table"""
        if not self.application_id:
            return
        
        # Map document types to their source variables and target columns
        documents = [
            ('student_photo_path', self.photo_path.get()),
            ('student_id_path', self.id_path.get()),
            ('father_photo_path', self.father_photo_path.get()),
            ('mother_photo_path', self.mother_photo_path.get()),
            ('grade_certificate_path', self.grade_certificate_path.get()),
        ]
        
        for column_name, doc_path in documents:
            if doc_path and doc_path != "No file selected":
                # Upload file to uploads folder
                uploaded_path = upload_file(doc_path, f"app_{self.application_id}_{column_name}", ALLOWED_IMAGE_EXTENSIONS | ALLOWED_DOCUMENT_EXTENSIONS)
                
                if uploaded_path:
                    # Update the specific column in applications table
                    try:
                        update_query = f"UPDATE applications SET {column_name}=%s WHERE id=%s"
                        execute_query(update_query, (uploaded_path, self.application_id))
                    except Exception as e:
                        print(f"Error updating {column_name}: {e}")
    
    def load_application_data(self):
        """Load existing application data from applications table"""
        if not self.application_id:
            return
        
        # Query columns in specific order matching your table structure
        # Table order: id, user_id, student_id, first_name, last_name, date_of_birth, gender, 
        # nationality, email, phone, address, city, state, postal_code,
        # father_name, father_occupation, father_phone, father_email,
        # mother_name, mother_occupation, mother_phone, mother_email,
        # guardian_name, guardian_relation, guardian_phone, guardian_email,
        # application_status, is_locked, locked_at, submitted_at,
        # student_photo_path, father_photo_path, mother_photo_path, student_id_path, grade_certificate_path,
        # selected_grade, reviewed_by, reviewed_at, review_notes, created_at, updated_at
        query = """
            SELECT first_name, last_name, date_of_birth, gender, nationality, email, phone,
                   address, city, state, postal_code,
                   father_name, father_occupation, father_phone, father_email,
                   mother_name, mother_occupation, mother_phone, mother_email,
                   guardian_name, guardian_relation, guardian_phone, guardian_email,
                   student_photo_path, father_photo_path, mother_photo_path, 
                   student_id_path, grade_certificate_path, selected_grade, is_locked
            FROM applications WHERE id=%s
        """
        data = execute_query(query, (self.application_id,), fetch=True, fetch_one=True)
        if not data:
            return

        # Populate student info fields (indices 0-10)
        self.first_name_entry.delete(0, tk.END)
        self.first_name_entry.insert(0, data[0] or "")
        self.last_name_entry.delete(0, tk.END)
        self.last_name_entry.insert(0, data[1] or "")
        
        if data[2]:
            # set DOB depending on widget type
            try:
                if DateEntry:
                    self.dob_entry.set_date(data[2])
                else:
                    self.dob_entry.delete(0, tk.END)
                    if hasattr(data[2], 'strftime'):
                        self.dob_entry.insert(0, data[2].strftime('%Y-%m-%d'))
                    else:
                        self.dob_entry.insert(0, str(data[2]))
            except Exception:
                try:
                    self.dob_entry.delete(0, tk.END)
                    self.dob_entry.insert(0, str(data[2]))
                except Exception:
                    pass
            self.update_age_and_grade()
        
        if data[3]:
            self.gender_combo.set(data[3])
        self.nationality_entry.delete(0, tk.END)
        self.nationality_entry.insert(0, data[4] or "Ethiopian")
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, data[5] or "")
        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, data[6] or "")
        self.address_entry.delete(0, tk.END)
        self.address_entry.insert(0, data[7] or "")
        self.city_entry.delete(0, tk.END)
        self.city_entry.insert(0, data[8] or "")
        self.state_entry.delete(0, tk.END)
        self.state_entry.insert(0, data[9] or "")
        self.postal_entry.delete(0, tk.END)
        self.postal_entry.insert(0, data[10] or "")

        # Populate parent info fields (indices 11-22)
        self.father_name_entry.delete(0, tk.END)
        self.father_name_entry.insert(0, data[11] or "")
        self.father_occupation_entry.delete(0, tk.END)
        self.father_occupation_entry.insert(0, data[12] or "")
        self.father_phone_entry.delete(0, tk.END)
        self.father_phone_entry.insert(0, data[13] or "")
        self.father_email_entry.delete(0, tk.END)
        self.father_email_entry.insert(0, data[14] or "")

        self.mother_name_entry.delete(0, tk.END)
        self.mother_name_entry.insert(0, data[15] or "")
        self.mother_occupation_entry.delete(0, tk.END)
        self.mother_occupation_entry.insert(0, data[16] or "")
        self.mother_phone_entry.delete(0, tk.END)
        self.mother_phone_entry.insert(0, data[17] or "")
        self.mother_email_entry.delete(0, tk.END)
        self.mother_email_entry.insert(0, data[18] or "")

        self.guardian_name_entry.delete(0, tk.END)
        self.guardian_name_entry.insert(0, data[19] or "")
        self.guardian_relation_entry.delete(0, tk.END)
        self.guardian_relation_entry.insert(0, data[20] or "")
        self.guardian_phone_entry.delete(0, tk.END)
        self.guardian_phone_entry.insert(0, data[21] or "")
        self.guardian_email_entry.delete(0, tk.END)
        self.guardian_email_entry.insert(0, data[22] or "")

        # Load document paths (indices 23-27)
        if data[23]:  # student_photo_path
            self.photo_path.set(data[23])
        if data[24]:  # father_photo_path
            self.father_photo_path.set(data[24])
        if data[25]:  # mother_photo_path
            self.mother_photo_path.set(data[25])
        if data[26]:  # student_id_path
            self.id_path.set(data[26])
        if data[27]:  # grade_certificate_path
            self.grade_certificate_path.set(data[27])
        
        # Set grade (index 28)
        if len(data) > 28 and data[28]:
            self.grade_var.set(data[28])
            try:
                self.grade_combo.set(data[28])
            except Exception:
                pass

        # Set Lock status (index 29)
        if len(data) > 29:
            self.is_locked = bool(data[29])

        # If application exists, open in view-only by default (unless locked flag indicates final lock)
        if self.application_id and (self.is_locked or self.view_only):
            self.disable_all_inputs()
    
    def disable_all_inputs(self):
        """Disable all input fields when locked"""
        for widget in [self.first_name_entry, self.last_name_entry, self.email_entry, self.phone_entry,
                      self.nationality_entry, self.address_entry, self.city_entry, self.state_entry, self.postal_entry,
                      self.father_name_entry, self.father_occupation_entry, self.father_phone_entry, self.father_email_entry,
                      self.mother_name_entry, self.mother_occupation_entry, self.mother_phone_entry, self.mother_email_entry,
                      self.guardian_name_entry, self.guardian_relation_entry, self.guardian_phone_entry, self.guardian_email_entry]:
            widget.config(state='disabled')
        
        self.gender_combo.config(state='disabled')
        self.dob_entry.config(state='disabled')
        try:
            self.grade_combo.config(state='disabled')
        except Exception:
            pass
        self.save_btn.config(state='disabled')
        self.agreement_btn.config(state='disabled')
    def enable_all_inputs(self):
        """Enable input fields for editing (if not locked)"""
        if self.is_locked:
            return
        for widget in [self.first_name_entry, self.last_name_entry, self.email_entry, self.phone_entry,
                      self.nationality_entry, self.address_entry, self.city_entry, self.state_entry, self.postal_entry,
                      self.father_name_entry, self.father_occupation_entry, self.father_phone_entry, self.father_email_entry,
                      self.mother_name_entry, self.mother_occupation_entry, self.mother_phone_entry, self.mother_email_entry,
                      self.guardian_name_entry, self.guardian_relation_entry, self.guardian_phone_entry, self.guardian_email_entry,
                      self.emer_name_entry, self.emer_phone_entry, self.emer_address_entry, self.emer_relation_entry]:
            try:
                widget.config(state='normal')
            except Exception:
                pass
        try:
            self.gender_combo.config(state='readonly')
            self.dob_entry.config(state='normal')
            self.grade_combo.config(state='readonly')
            self.save_btn.config(state='normal')
            self.agreement_btn.config(state='normal')
            # When enabling for edit, clear view_only flag
            self.view_only = False
        except Exception:
            pass

    def view_application(self):
        """Set form to read-only for viewing"""
        # Disable editing but keep window open
        self.disable_all_inputs()
        messagebox.showinfo("View Mode", "Form is now in view (read-only) mode.")

    def edit_application(self):
        """Enable form fields for editing if not locked"""
        if self.is_locked:
            messagebox.showwarning("Locked", "Application is locked and cannot be edited.")
            return
        self.enable_all_inputs()
        messagebox.showinfo("Edit Mode", "You can now edit the application. Remember to Save Draft.")

    def delete_application(self):
        """Delete the application and its documents (with confirmation)"""
        if not self.application_id:
            messagebox.showwarning("No Application", "No application to delete.")
            return

        if self.is_locked:
            messagebox.showwarning("Locked", "Locked applications cannot be deleted.")
            return

        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to permanently delete this application? This cannot be undone."):
            return

        try:
            # Delete documents first
            execute_query("DELETE FROM application_documents WHERE application_id=%s", (self.application_id,))
            # Delete application
            execute_query("DELETE FROM applications WHERE id=%s", (self.application_id,))
            messagebox.showinfo("Deleted", "Application and associated documents deleted successfully.")
            # Save scroll position, then close
            try:
                self.save_scroll_position()
            except Exception:
                pass
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete application:\n{e}")

    def update_age_and_grade(self):
        """Calculate age from DOB and set grade options"""
        try:
            # dob_entry may be a tkcalendar.DateEntry or a simple Entry with YYYY-MM-DD
            if DateEntry and hasattr(self.dob_entry, 'get_date'):
                dob = self.dob_entry.get_date()
            else:
                raw = self.dob_entry.get().strip()
                if not raw:
                    self.age_var.set("")
                    return
                try:
                    dob = datetime.strptime(raw, "%Y-%m-%d").date()
                except Exception:
                    # invalid format
                    self.age_var.set("")
                    return
            today = datetime.today().date()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            self.age_var.set(str(age))

            # Set grade options based on age
            if age < 7:
                values = ["KG O", "KG 1", "KG 2", "KG 3"]
            else:
                values = [f"Grade {i}" for i in range(1, 11)] + \
                         ["Grade 11 Natural", "Grade 11 Social", "Grade 12 Natural", "Grade 12 Social"]

            self.grade_combo['values'] = values
            # if current grade not in values, clear
            if self.grade_var.get() not in values:
                self.grade_var.set('')
                self.grade_combo.set('')
        except Exception:
            pass

    def show_calendar_popup(self):
        """Show a simple calendar popup to pick a date (YYYY-MM-DD)"""
        try:
            # Determine starting month/year from current entry value or today
            raw = self.dob_entry.get().strip() if hasattr(self.dob_entry, 'get') else ''
            try:
                start_date = datetime.strptime(raw, "%Y-%m-%d").date()
                year, month = start_date.year, start_date.month
            except Exception:
                today = datetime.today().date()
                year, month = today.year, today.month

            cal_win = tk.Toplevel(self.window)
            cal_win.transient(self.window)
            cal_win.title("Pick Date")

            sel = {'year': year, 'month': month}

            def render():
                for w in cal_frame.winfo_children():
                    w.destroy()
                header = tk.Frame(cal_frame)
                header.pack()
                tk.Button(header, text="<", command=prev_month).pack(side='left')
                tk.Label(header, text=f"{sel['year']}-{sel['month']:02d}", width=12).pack(side='left')
                tk.Button(header, text=">", command=next_month).pack(side='left')

                wkdays = ['Mo','Tu','We','Th','Fr','Sa','Su']
                days = tk.Frame(cal_frame)
                days.pack()
                for i, d in enumerate(wkdays):
                    tk.Label(days, text=d, width=4).grid(row=0, column=i)

                m = calendar.monthcalendar(sel['year'], sel['month'])
                for r, week in enumerate(m, start=1):
                    for c, day in enumerate(week):
                        if day == 0:
                            tk.Label(days, text='', width=4).grid(row=r, column=c)
                        else:
                            b = tk.Button(days, text=str(day), width=4, command=lambda d=day: pick_day(d))
                            b.grid(row=r, column=c)

            def prev_month():
                if sel['month'] == 1:
                    sel['month'] = 12
                    sel['year'] -= 1
                else:
                    sel['month'] -= 1
                render()

            def next_month():
                if sel['month'] == 12:
                    sel['month'] = 1
                    sel['year'] += 1
                else:
                    sel['month'] += 1
                render()

            def pick_day(day):
                val = f"{sel['year']}-{sel['month']:02d}-{day:02d}"
                try:
                    self.dob_entry.delete(0, tk.END)
                    self.dob_entry.insert(0, val)
                except Exception:
                    pass
                self.update_age_and_grade()
                cal_win.destroy()

            cal_frame = tk.Frame(cal_win)
            cal_frame.pack(padx=10, pady=10)
            render()
        except Exception as e:
            messagebox.showerror('Calendar Error', f'Failed to open calendar picker:\n{e}')

    def save_scroll_position(self):
        """Save the current canvas scroll position for this user"""
        try:
            if self.canvas:
                pos = self.canvas.yview()[0]
                with open(self.scroll_file, 'w') as sf:
                    sf.write(str(pos))
        except Exception:
            pass

    def on_close(self):
        """Handler for closing window: save scroll position then destroy"""
        try:
            self.save_scroll_position()
        except Exception:
            pass
        try:
            self.window.destroy()
        except Exception:
            pass

    # ------------------ Admin actions ------------------
    def admin_approve(self):
        """Admin: approve application, optionally create student account."""
        if not self.application_id:
            messagebox.showwarning("No Application", "No application loaded to approve.")
            return

        if not messagebox.askyesno("Approve Application", "Approve this application? This will mark it as Approved."):
            return

        notes = simpledialog.askstring("Review Notes", "Optional review notes:")

        # Create student account option
        create_account = messagebox.askyesno("Create Student", "Also create a student account and record from this application?")

        # fetch application data
        app = execute_query("SELECT student_id, first_name, last_name, date_of_birth, gender, email, phone, address, city, state, postal_code FROM applications WHERE id=%s", (self.application_id,), fetch=True, fetch_one=True)

        username = None
        created_user_id = None
        try:
            if create_account and app:
                student_id_code = app[0]
                first_name = app[1]
                last_name = app[2]
                dob = app[3]
                gender = app[4]
                email = app[5]
                phone = app[6]
                address = app[7]
                city = app[8]
                state = app[9]
                postal = app[10]

                username = (email.split('@')[0] if email else (student_id_code or f"app{self.application_id}"))
                # create user (uses hashing inside utils.create_user)
                created_user_id = create_user(username, "student123", 'student')

                if created_user_id:
                    # Create student record
                    student_query = """
                        INSERT INTO students (user_id, student_id, first_name, last_name, 
                                             date_of_birth, gender, email, phone, address, 
                                             city, state, postal_code, admission_date)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURDATE())
                    """
                    execute_query(student_query, (created_user_id, student_id_code, first_name, last_name,
                                                 dob, gender, email, phone, address,
                                                 city, state, postal))
                    
                    # Create registration record
                    from config import ACADEMIC_YEAR
                    reg_query = """
                        INSERT INTO student_registrations (student_id, first_name, last_name, 
                                                         gender, grade_level, academic_year, 
                                                         application_id, registration_status, registration_date)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'Registered', CURRENT_TIMESTAMP)
                    """
                    execute_query(reg_query, (student_id_code, first_name, last_name, gender, 
                                                 self.grade_var.get(), ACADEMIC_YEAR, self.application_id))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to create user/student:\n{e}")
            return

        try:
            execute_query("""
                UPDATE applications SET application_status='Approved', reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP, review_notes=%s
                WHERE id=%s
            """, (self.user_id, notes or '', self.application_id))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update application status:\n{e}")
            return

        msg = "Application approved!"
        if username and created_user_id:
            msg += f"\n\nUsername: {username}\nPassword: student123"

        messagebox.showinfo("Approved", msg)
        # Refresh view
        try:
            self.load_application_data()
        except Exception:
            pass

    def admin_reject(self):
        """Admin: reject application with notes."""
        if not self.application_id:
            messagebox.showwarning("No Application", "No application loaded to reject.")
            return

        notes = simpledialog.askstring("Rejection Notes", "Enter rejection reason:")
        if notes is None:
            return

        try:
            execute_query("""
                UPDATE applications SET application_status='Rejected', reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP, review_notes=%s
                WHERE id=%s
            """, (self.user_id, notes, self.application_id))
            messagebox.showinfo("Rejected", "Application has been rejected.")
            try:
                self.load_application_data()
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reject application:\n{e}")
    
    def on_close(self):
        """Handle window close"""
        try:
            self.canvas.unbind_all("<MouseWheel>")
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")
        except:
            pass
        if self.view_only or self.is_locked:
            self.window.destroy()
        else:
            if messagebox.askyesno("Close", "Close application form? Unsaved changes may be lost."):
                self.window.destroy()

    def edit_application(self):
        """Enable editing if not locked"""
        if self.is_locked:
            messagebox.showinfo("Locked", "This application has been submitted/locked and cannot be edited.")
            return
        
        # Check status from DB specifically to match user requirement
        # Students can edit ONLY if status is draft (or similar initial state)
        if self.application_id:
            try:
                status = execute_query("SELECT application_status FROM applications WHERE id=%s", (self.application_id,), fetch=True, fetch_one=True)[0]
                if status not in ['Draft', 'Pending']: # Assuming Pending might be editable until Submitted? Usually 'Draft'.
                    if status in ['Submitted', 'Under Review', 'Approved', 'Rejected']:
                         messagebox.showinfo("Restricted", f"Application is {status}. You cannot edit it anymore.")
                         return
            except Exception:
                pass

        self.view_only = False
        self.enable_all_inputs()
        self.save_btn.config(state='normal')
        self.agreement_btn.config(state='normal')
        self.edit_btn.config(state='disabled')
        messagebox.showinfo("Edit Mode", "You can now edit your application. Don't forget to Save.")

    def delete_application(self):
        """Delete draft application"""
        if self.is_locked:
            messagebox.showerror("Error", "Cannot delete a submitted application.")
            return
            
        if messagebox.askyesno("Delete", "Are you sure you want to delete this application?"):
            try:
                execute_query("DELETE FROM applications WHERE id=%s", (self.application_id,))
                self.window.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def view_application(self):
        """Switch to view only mode"""
        self.view_only = True
        self.disable_all_inputs()
        self.save_btn.config(state='disabled')
        self.agreement_btn.config(state='disabled')
        self.edit_btn.config(state='normal')

    def disable_all_inputs(self):
        """Disable all input fields"""
        for child in self.window.winfo_children():
            self.disable_widget(child)
            
    def disable_widget(self, widget):
        try:
            if isinstance(widget, (ttk.Entry, ttk.Combobox, tk.Entry, tk.Button)):
                if widget not in [self.edit_btn, self.view_btn, self.delete_btn, self.window.nametowidget(self.window.winfo_children()[0].winfo_children()[1])]: # Exclude control buttons and top Check button
                     # Special check to keep 'Close' button in header enabled
                     # The header close button is usually created early. 
                     # We can just re-enable specific buttons after disabling all
                     widget.state(['disabled']) if isinstance(widget, ttk.Widget) else widget.configure(state='disabled')
            
            for child in widget.winfo_children():
                self.disable_widget(child)
        except Exception:
            pass
        # Always ensure Edit/View/Close/Delete (if draft) buttons are enabled logic handled in caller 
        # But here we just disable form inputs. 
        # Re-enable main control buttons explicitly
        try:
            self.edit_btn.config(state='normal')
            self.view_btn.config(state='normal')
            if not self.is_locked: 
                self.delete_btn.config(state='normal')
            
            # Re-enable header close button (it's the second child of the first frame usually)
            # A safer way is to identifying it by text or reference if we had one.
            # We implemented self.on_close attached to a button.
            pass
        except: 
            pass

    def enable_all_inputs(self):
        """Enable all input fields"""
        for child in self.window.winfo_children():
            self.enable_widget(child)
            
    def enable_widget(self, widget):
        try:
            if isinstance(widget, (ttk.Entry, ttk.Combobox, tk.Entry, tk.Button)):
                 widget.state(['!disabled']) if isinstance(widget, ttk.Widget) else widget.configure(state='normal')
            
            for child in widget.winfo_children():
                self.enable_widget(child)
        except Exception:
            pass

    def admin_approve(self):
        if messagebox.askyesno("Approve", "Approve Application?"):
             # Logic to approve (update status)
             try:
                 execute_query("UPDATE applications SET application_status='Approved', reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP WHERE id=%s", (self.user_id, self.application_id))
                 messagebox.showinfo("Success", "Application Approved")
                 self.window.destroy()
             except Exception as e:
                 messagebox.showerror("Error", str(e))

    def admin_reject(self):
         reason = simpledialog.askstring("Reject", "Reason for rejection:")
         if reason:
             try:
                 execute_query("UPDATE applications SET application_status='Rejected', review_notes=%s, reviewed_by=%s, reviewed_at=CURRENT_TIMESTAMP WHERE id=%s", (reason, self.user_id, self.application_id))
                 messagebox.showinfo("Success", "Application Rejected")
                 self.window.destroy()
             except Exception as e:
                 messagebox.showerror("Error", str(e))

    def _on_mouse_wheel(self, event):
        """Handle mouse wheel scrolling"""
        try:
            if not self.canvas.winfo_exists(): return
            if event.num == 4: # Linux scroll up
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5: # Linux scroll down
                self.canvas.yview_scroll(1, "units")
            else: # Windows/Mac
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass
