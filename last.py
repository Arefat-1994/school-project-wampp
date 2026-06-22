import mysql.connector
from mysql.connector import Error
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import shutil
from datetime import datetime
from PIL import Image, ImageTk

# ------------------- DATABASE CONFIG -------------------
hostname = 'localhost'
database = 'school'
db_username = 'root'
pwd = ''
port_id = 3307

def create_connection():
    try:
        conn = mysql.connector.connect(
            host=hostname,
            database=database,
            user=db_username,
            password=pwd,
            port=port_id,
            charset="utf8mb4",
            collation="utf8mb4_general_ci"
        )
        return conn
    except Error as e:
        messagebox.showerror("DB Error", f"Could not connect:\n{e}")
        return None

# ------------------- LOGIN / REGISTER -------------------
def login():
    user = username_entry.get().strip()
    password = password_entry.get().strip()
    if not user or not password:
        messagebox.showwarning("Input Error", "Please enter username and password.")
        return

    conn = create_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (user, password))
        result = cursor.fetchone()
        
        if result:
            messagebox.showinfo("Login Success", f"Welcome, {user}!")
            login_window.destroy()
            open_main_app()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")
    except Exception as e:
        messagebox.showerror("DB Error", f"Login failed:\n{e}")
    finally:
        cursor.close()
        conn.close()

def register():
    user = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_combobox.get()
    
    if not user or not password:
        messagebox.showwarning("Input Error", "Please enter username and password.")
        return
    
    if role == "Select Role" or not role:
        messagebox.showwarning("Input Error", "Please select a role.")
        return

    conn = create_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (user, password, role))
        conn.commit()
        messagebox.showinfo("Registration Success", f"User registered successfully as {role}!")
        username_entry.delete(0, tk.END)
        password_entry.delete(0, tk.END)
        role_combobox.set("Select Role")
    except mysql.connector.IntegrityError:
        conn.rollback()
        messagebox.showerror("Error", "Username already exists!")
    except Exception as e:
        conn.rollback()
        messagebox.showerror("Error", f"Failed to register user:\n{e}")
    finally:
        cursor.close()
        conn.close()

# ------------------- MAIN APP -------------------
def open_main_app():
    app = tk.Tk()
    app.title("Student & Lecturer Management")
    app.geometry("1000x600")
    app.configure(bg="#f0f2f5")
    app.minsize(800, 500)

    # ------------------- HEADER -------------------
    header = tk.Frame(app, bg="#4a90e2", height=60)
    header.grid(row=0, column=0, columnspan=2, sticky="ew")
    tk.Label(header, text="Management System", bg="#4a90e2", fg="white",
             font=("Segoe UI", 18, "bold")).pack(pady=10)

    # ------------------- TABLE SELECTION -------------------
    table_frame = tk.LabelFrame(app, text="Select Table", bg="#f0f2f5", font=("Segoe UI", 10))
    table_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
    table_var = tk.StringVar(value="cs")

    # ------------------- STUDENT FRAME -------------------
    student_frame = tk.Frame(app, bg="#f0f2f5", bd=2)
    student_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)

    tk.Label(student_frame, text="Student Name:", bg="#f0f2f5").grid(row=0, column=0, sticky="w", pady=5)
    student_name_entry = ttk.Entry(student_frame)
    student_name_entry.grid(row=0, column=1, sticky="ew", pady=5)

    tk.Label(student_frame, text="Roll Number:", bg="#f0f2f5").grid(row=1, column=0, sticky="w", pady=5)
    roll_entry = ttk.Entry(student_frame)
    roll_entry.grid(row=1, column=1, sticky="ew", pady=5)

    tk.Label(student_frame, text="Age:", bg="#f0f2f5").grid(row=2, column=0, sticky="w", pady=5)
    age_entry = ttk.Entry(student_frame)
    age_entry.grid(row=2, column=1, sticky="ew", pady=5)

    tk.Label(student_frame, text="Gender:", bg="#f0f2f5").grid(row=3, column=0, sticky="w", pady=5)
    gender_combobox = ttk.Combobox(student_frame, values=["Male", "Female", "Other"])
    gender_combobox.grid(row=3, column=1, sticky="ew", pady=5)
    gender_combobox.set("Select Gender")

    # Profile Picture Upload
    tk.Label(student_frame, text="Profile Picture:", bg="#f0f2f5").grid(row=4, column=0, sticky="w", pady=5)
    student_profile_path = tk.StringVar(value="No file selected")
    tk.Label(student_frame, textvariable=student_profile_path, bg="#f0f2f5", fg="#666", wraplength=200).grid(row=4, column=1, sticky="w", pady=5)
    
    # Image preview label
    student_image_label = tk.Label(student_frame, bg="#f0f2f5", text="No image", relief="solid", borderwidth=1)
    student_image_label.grid(row=6, column=0, columnspan=2, pady=10)
    student_image_label.image = None  # Keep a reference
    
    def upload_student_profile():
        file_path = filedialog.askopenfilename(
            title="Select Profile Picture",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All Files", "*.*")]
        )
        if file_path:
            student_profile_path.set(file_path)
            # Show preview
            try:
                img = Image.open(file_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                student_image_label.config(image=photo, text="")
                student_image_label.image = photo
            except Exception as e:
                student_image_label.config(text=f"Error loading image", image="")
                student_image_label.image = None
    
    ttk.Button(student_frame, text="Upload Picture", command=upload_student_profile).grid(row=5, column=1, sticky="w", pady=5)

    student_frame.columnconfigure(1, weight=1)

    # ------------------- LECTURER FRAME -------------------
    lecturer_frame = tk.Frame(app, bg="#f0f2f5", bd=2)
    lecturer_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
    lecturer_frame.grid_remove()  # hide initially

    tk.Label(lecturer_frame, text="Lecturer Name:", bg="#f0f2f5").grid(row=0, column=0, sticky="w", pady=5)
    lecturer_name_entry = ttk.Entry(lecturer_frame)
    lecturer_name_entry.grid(row=0, column=1, sticky="ew", pady=5)

    tk.Label(lecturer_frame, text="Department:", bg="#f0f2f5").grid(row=1, column=0, sticky="w", pady=5)
    department_combobox = ttk.Combobox(lecturer_frame, values=["CS", "Math", "Physics", "Chemistry"])
    department_combobox.grid(row=1, column=1, sticky="ew", pady=5)
    department_combobox.set("Select Department")

    tk.Label(lecturer_frame, text="Email:", bg="#f0f2f5").grid(row=2, column=0, sticky="w", pady=5)
    email_entry = ttk.Entry(lecturer_frame)
    email_entry.grid(row=2, column=1, sticky="ew", pady=5)

    tk.Label(lecturer_frame, text="Phone:", bg="#f0f2f5").grid(row=3, column=0, sticky="w", pady=5)
    phone_entry = ttk.Entry(lecturer_frame)
    phone_entry.grid(row=3, column=1, sticky="ew", pady=5)

    # Profile Picture Upload
    tk.Label(lecturer_frame, text="Profile Picture:", bg="#f0f2f5").grid(row=4, column=0, sticky="w", pady=5)
    lecturer_profile_path = tk.StringVar(value="No file selected")
    tk.Label(lecturer_frame, textvariable=lecturer_profile_path, bg="#f0f2f5", fg="#666", wraplength=200).grid(row=4, column=1, sticky="w", pady=5)
    
    # Image preview label
    lecturer_image_label = tk.Label(lecturer_frame, bg="#f0f2f5", text="No image", relief="solid", borderwidth=1)
    lecturer_image_label.grid(row=6, column=0, columnspan=2, pady=10)
    lecturer_image_label.image = None  # Keep a reference
    
    def upload_lecturer_profile():
        file_path = filedialog.askopenfilename(
            title="Select Profile Picture",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All Files", "*.*")]
        )
        if file_path:
            lecturer_profile_path.set(file_path)
            # Show preview
            try:
                img = Image.open(file_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                lecturer_image_label.config(image=photo, text="")
                lecturer_image_label.image = photo
            except Exception as e:
                lecturer_image_label.config(text=f"Error loading image", image="")
                lecturer_image_label.image = None
    
    ttk.Button(lecturer_frame, text="Upload Picture", command=upload_lecturer_profile).grid(row=5, column=1, sticky="w", pady=5)

    lecturer_frame.columnconfigure(1, weight=1)

    # ------------------- SWITCH FRAMES -------------------
    def switch_fields():
        if table_var.get() == "cs":
            lecturer_frame.grid_remove()
            student_frame.grid()
            setup_tree(columns_student)
            load_data("cs")
        else:
            student_frame.grid_remove()
            lecturer_frame.grid()
            setup_tree(columns_lecturer)
            load_data("lecturer")

    ttk.Radiobutton(table_frame, text="Student (CS)", variable=table_var, value="cs", command=switch_fields).pack(side="left", padx=10, pady=5)
    ttk.Radiobutton(table_frame, text="Lecturer", variable=table_var, value="lecturer", command=switch_fields).pack(side="left", padx=10, pady=5)

    # ------------------- TREEVIEW -------------------
    tree_frame = tk.Frame(app)
    tree_frame.grid(row=2, column=1, rowspan=2, sticky="nsew", padx=10, pady=5)

    columns_student = ("ID", "Name", "Roll", "Age", "Gender", "Profile Pic")
    columns_lecturer = ("ID", "Name", "Department", "Email", "Phone", "Profile Pic")
    tree = ttk.Treeview(tree_frame, columns=columns_student, show="headings")

    tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    tree_scroll.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True)

    def setup_tree(columns):
        tree["columns"] = columns
        tree.delete(*tree.get_children())
        for col in columns:
            tree.heading(col, text=col)
            if col == "Profile Pic":
                tree.column(col, width=200, anchor="center")
            else:
                tree.column(col, width=120, anchor="center")

    setup_tree(columns_student)

    # ------------------- DETAIL VIEW PANEL -------------------
    detail_frame = tk.LabelFrame(app, text="Profile Picture", bg="#f0f2f5", font=("Segoe UI", 10, "bold"))
    detail_frame.grid(row=2, column=2, sticky="nsew", padx=10, pady=5)
    
    detail_image_label = tk.Label(detail_frame, bg="#f0f2f5", text="Select a record to view profile picture", 
                                   relief="solid", borderwidth=1, width=20, height=10)
    detail_image_label.pack(padx=10, pady=10, fill="both", expand=True)
    detail_image_label.image = None
    
    detail_name_label = tk.Label(detail_frame, bg="#f0f2f5", text="", font=("Segoe UI", 10, "bold"))
    detail_name_label.pack(pady=5)
    
    def on_tree_select(event):
        """Display profile picture when a record is selected"""
        selected = tree.selection()
        if not selected:
            return
        
        data = tree.item(selected[0])["values"]
        if not data:
            return
        
        # Get profile picture path (last column)
        profile_pic_path = data[-1] if len(data) > 0 else None
        name = data[1] if len(data) > 1 else "Unknown"
        
        detail_name_label.config(text=name)
        
        if profile_pic_path and profile_pic_path != "None":
            try:
                # Construct full path
                full_path = os.path.join(os.path.dirname(__file__), profile_pic_path)
                if os.path.exists(full_path):
                    img = Image.open(full_path)
                    img.thumbnail((200, 200))
                    photo = ImageTk.PhotoImage(img)
                    detail_image_label.config(image=photo, text="")
                    detail_image_label.image = photo
                else:
                    detail_image_label.config(text="Image file not found", image="")
                    detail_image_label.image = None
            except Exception as e:
                detail_image_label.config(text=f"Error loading image:\n{str(e)[:50]}", image="")
                detail_image_label.image = None
        else:
            detail_image_label.config(text="No profile picture", image="")
            detail_image_label.image = None
    
    tree.bind("<<TreeviewSelect>>", on_tree_select)

    # ------------------- SEARCH -------------------
    search_frame = tk.Frame(app, bg="#f0f2f5")
    search_frame.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
    search_var = tk.StringVar()
    tk.Label(search_frame, text="Search:", bg="#f0f2f5").pack(side="left", padx=5)
    search_entry = ttk.Entry(search_frame, textvariable=search_var)
    search_entry.pack(side="left", fill="x", expand=True, padx=5)

    def search_records(*args):
        query = search_var.get().lower()
        for row in tree.get_children():
            tree.delete(row)
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        table = table_var.get()
        try:
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            for row in rows:
                if any(query in str(val).lower() for val in row):
                    tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to search:\n{e}")
        finally:
            cursor.close()
            conn.close()

    search_var.trace("w", search_records)

    # ------------------- LOAD DATA -------------------
    def load_data(table):
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        tree.delete(*tree.get_children())
        try:
            cursor.execute(f"SELECT * FROM {table} ORDER BY id")
            rows = cursor.fetchall()
            for row in rows:
                tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to load data:\n{e}")
        finally:
            cursor.close()
            conn.close()

    # ------------------- SUBMIT -------------------
    def submit_data():
        if table_var.get() == "cs":
            name = student_name_entry.get().strip()
            roll = roll_entry.get().strip()
            age = age_entry.get().strip()
            gender = gender_combobox.get()
            if not name or not roll or not age or gender == "Select Gender":
                messagebox.showwarning("Input Error", "Please fill all student fields.")
                return
            try:
                age = int(age)
            except ValueError:
                messagebox.showerror("Input Error", "Age must be a number.")
                return
            
            # Handle profile picture
            profile_pic_path = None
            if student_profile_path.get() != "No file selected":
                try:
                    # Create uploads directory if it doesn't exist
                    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
                    os.makedirs(uploads_dir, exist_ok=True)
                    
                    # Generate unique filename
                    original_file = student_profile_path.get()
                    file_ext = os.path.splitext(original_file)[1]
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    new_filename = f"student_{roll}_{timestamp}{file_ext}"
                    destination = os.path.join(uploads_dir, new_filename)
                    
                    # Copy file to uploads folder
                    shutil.copy2(original_file, destination)
                    profile_pic_path = f"uploads/{new_filename}"
                except Exception as e:
                    messagebox.showerror("File Error", f"Failed to upload profile picture:\n{e}")
                    return
            
            conn = create_connection()
            if not conn:
                return
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO cs (student_name, roll_number, age, gender, profile_pic) VALUES (%s,%s,%s,%s,%s)",
                               (name, roll, age, gender, profile_pic_path))
                conn.commit()
                student_name_entry.delete(0, tk.END)
                roll_entry.delete(0, tk.END)
                age_entry.delete(0, tk.END)
                gender_combobox.set("Select Gender")
                student_profile_path.set("No file selected")
                student_image_label.config(text="No image", image="")
                student_image_label.image = None
                load_data("cs")
                messagebox.showinfo("Success", "Student added successfully!")
            except Exception as e:
                conn.rollback()
                messagebox.showerror("DB Error", f"Failed to insert student:\n{e}")
            finally:
                cursor.close()
                conn.close()
        else:
            name = lecturer_name_entry.get().strip()
            dept = department_combobox.get()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip() or "Not specified"
            if not name or dept == "Select Department" or not email:
                messagebox.showwarning("Input Error", "Please fill all lecturer fields.")
                return
            
            # Handle profile picture
            profile_pic_path = None
            if lecturer_profile_path.get() != "No file selected":
                try:
                    # Create uploads directory if it doesn't exist
                    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
                    os.makedirs(uploads_dir, exist_ok=True)
                    
                    # Generate unique filename
                    original_file = lecturer_profile_path.get()
                    file_ext = os.path.splitext(original_file)[1]
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    new_filename = f"lecturer_{name.replace(' ', '_')}_{timestamp}{file_ext}"
                    destination = os.path.join(uploads_dir, new_filename)
                    
                    # Copy file to uploads folder
                    shutil.copy2(original_file, destination)
                    profile_pic_path = f"uploads/{new_filename}"
                except Exception as e:
                    messagebox.showerror("File Error", f"Failed to upload profile picture:\n{e}")
                    return
            
            conn = create_connection()
            if not conn:
                return
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO lecturer (lecturer_name, department, email, phone, profile_pic) VALUES (%s,%s,%s,%s,%s)",
                               (name, dept, email, phone, profile_pic_path))
                conn.commit()
                lecturer_name_entry.delete(0, tk.END)
                department_combobox.set("Select Department")
                email_entry.delete(0, tk.END)
                phone_entry.delete(0, tk.END)
                lecturer_profile_path.set("No file selected")
                lecturer_image_label.config(text="No image", image="")
                lecturer_image_label.image = None
                load_data("lecturer")
                messagebox.showinfo("Success", "Lecturer added successfully!")
            except Exception as e:
                conn.rollback()
                messagebox.showerror("DB Error", f"Failed to insert lecturer:\n{e}")
            finally:
                cursor.close()
                conn.close()

    # ------------------- EDIT -------------------
    def edit_record():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record to edit.")
            return
        data = tree.item(selected[0])["values"]
        table = table_var.get()
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            if table == "cs":
                name = simpledialog.askstring("Edit Name", "Student Name:", initialvalue=data[1])
                roll = simpledialog.askstring("Edit Roll Number", "Roll Number:", initialvalue=data[2])
                age = simpledialog.askinteger("Edit Age", "Age:", initialvalue=data[3])
                gender = simpledialog.askstring("Edit Gender", "Gender:", initialvalue=data[4])
                cursor.execute("UPDATE cs SET student_name=%s, roll_number=%s, age=%s, gender=%s WHERE id=%s",
                               (name, roll, age, gender, data[0]))
            else:
                name = simpledialog.askstring("Edit Name", "Lecturer Name:", initialvalue=data[1])
                dept = simpledialog.askstring("Edit Dept", "Department:", initialvalue=data[2])
                email = simpledialog.askstring("Edit Email", "Email:", initialvalue=data[3])
                phone = simpledialog.askstring("Edit Phone", "Phone:", initialvalue=data[4])
                cursor.execute("UPDATE lecturer SET lecturer_name=%s, department=%s, email=%s, phone=%s WHERE id=%s",
                               (name, dept, email, phone, data[0]))
            conn.commit()
            load_data(table)
        except Exception as e:
            conn.rollback()
            messagebox.showerror("DB Error", f"Failed to edit:\n{e}")
        finally:
            cursor.close()
            conn.close()

    # ------------------- DELETE -------------------
    def delete_record():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record to delete.")
            return
        data = tree.item(selected[0])["values"]
        table = table_var.get()
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?"):
            return
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            cursor.execute(f"DELETE FROM {table} WHERE id=%s", (data[0],))
            conn.commit()
            load_data(table)
        except Exception as e:
            conn.rollback()
            messagebox.showerror("DB Error", f"Failed to delete:\n{e}")
        finally:
            cursor.close()
            conn.close()

    # ------------------- EXPORT TO EXCEL -------------------
    def export_excel():
        table = table_var.get()
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            if table == "cs":
                columns = ["ID", "Name", "Roll", "Age", "Gender", "Profile Pic"]
            else:
                columns = ["ID", "Name", "Department", "Email", "Phone", "Profile Pic"]
            df = pd.DataFrame(rows, columns=columns)
            file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                     filetypes=[("Excel files", "*.xlsx")])
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Export", "Exported to Excel successfully!")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export:\n{e}")
        finally:
            cursor.close()
            conn.close()

    # ------------------- EXPORT TO PDF -------------------
    def export_pdf():
        table = table_var.get()
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        try:
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            if table == "cs":
                columns = ["ID", "Name", "Roll", "Age", "Gender", "Profile Pic"]
            else:
                columns = ["ID", "Name", "Department", "Email", "Phone", "Profile Pic"]
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                                     filetypes=[("PDF files", "*.pdf")])
            if file_path:
                c = canvas.Canvas(file_path, pagesize=letter)
                width, height = letter
                y = height - 50
                c.setFont("Helvetica-Bold", 12)
                c.drawString(30, y, " | ".join(columns))
                y -= 20
                c.setFont("Helvetica", 10)
                for row in rows:
                    c.drawString(30, y, " | ".join(str(r) for r in row))
                    y -= 20
                    if y < 50:
                        c.showPage()
                        y = height - 50
                c.save()
                messagebox.showinfo("Export", "Exported to PDF successfully!")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export:\n{e}")
        finally:
            cursor.close()
            conn.close()

    # ------------------- BUTTONS -------------------
    button_frame = tk.Frame(app, bg="#f0f2f5")
    button_frame.grid(row=3, column=1, sticky="ew", padx=10, pady=5)
    ttk.Button(button_frame, text="Submit", command=submit_data).pack(side="left", padx=5)
    ttk.Button(button_frame, text="Edit", command=edit_record).pack(side="left", padx=5)
    ttk.Button(button_frame, text="Delete", command=delete_record).pack(side="left", padx=5)
    ttk.Button(button_frame, text="Export Excel", command=export_excel).pack(side="left", padx=5)
    ttk.Button(button_frame, text="Export PDF", command=export_pdf).pack(side="left", padx=5)

    # ------------------- GRID CONFIGURE -------------------
    app.columnconfigure(0, weight=1)
    app.columnconfigure(1, weight=2)
    app.columnconfigure(2, weight=1)  # Detail panel column
    app.rowconfigure(2, weight=1)

    # Initial load
    student_frame.grid()
    load_data("cs")

    app.mainloop()

# ------------------- LOGIN WINDOW -------------------
login_window = tk.Tk()
login_window.title("Login / Register")
login_window.geometry("400x300")
login_window.configure(bg="#f0f2f5")
login_window.resizable(True, True)

header = tk.Frame(login_window, bg="#4a90e2", height=60)
header.pack(fill="x")
tk.Label(header, text="Login / Register", bg="#4a90e2", fg="white", font=("Segoe UI", 16, "bold")).pack(pady=10)

login_frame = tk.Frame(login_window, bg="#f0f2f5")
login_frame.pack(pady=20, padx=20, fill="x")

ttk.Label(login_frame, text="Username:").grid(row=0, column=0, sticky="w", pady=5)
username_entry = ttk.Entry(login_frame)
username_entry.grid(row=0, column=1, sticky="ew", pady=5)

ttk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky="w", pady=5)
password_entry = ttk.Entry(login_frame, show="*")
password_entry.grid(row=1, column=1, sticky="ew", pady=5)

ttk.Label(login_frame, text="Role (for registration):").grid(row=2, column=0, sticky="w", pady=5)
role_combobox = ttk.Combobox(login_frame, values=["admin", "student", "lecturer"], state="readonly")
role_combobox.grid(row=2, column=1, sticky="ew", pady=5)
role_combobox.set("Select Role")

login_frame.columnconfigure(1, weight=1)

tk.Button(login_frame, text="Login", bg="#4a90e2", fg="white", width=12, font=("Segoe UI", 10, "bold"), command=login).grid(row=3, column=0, pady=15)
tk.Button(login_frame, text="Register", bg="#4a90e2", fg="white", width=12, font=("Segoe UI", 10, "bold"), command=register).grid(row=3, column=1, pady=15)

login_window.mainloop()
