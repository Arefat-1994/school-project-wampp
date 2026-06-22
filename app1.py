import mysql.connector
from mysql.connector import Error
from utils import hash_password, verify_password
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# ------------------- DATABASE CONFIG (WAMP) -------------------
hostname = 'localhost'
database = 'school'
username = 'root'
pwd = ''
port_id = 3307

def create_connection():
    try:
        conn = mysql.connector.connect(
            host=hostname,
            user=username,
            password=pwd,
            database=database,
            port=port_id,
            charset="utf8mb4"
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
        cursor.execute("SELECT password, role FROM users WHERE username=%s", (user,))
        row = cursor.fetchone()
    except Exception as e:
        messagebox.showerror("DB Error", f"Login failed:\n{e}")
        row = None
    finally:
        cursor.close()
        conn.close()

    if row and verify_password(password, row[0]):
        messagebox.showinfo("Login Success", f"Welcome, {user}!")
        login_window.destroy()
        open_main_app()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password.")

def register():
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
        hashed = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (user, hashed)
        )
        conn.commit()
        messagebox.showinfo("Registration Success", "User registered successfully!")
    except Error as e:
        conn.rollback()
        messagebox.showerror("Error", f"Registration failed:\n{e}")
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
    tk.Label(
        header,
        text="Management System",
        bg="#4a90e2",
        fg="white",
        font=("Segoe UI", 18, "bold")
    ).pack(pady=10)

    # ------------------- TABLE SELECTION -------------------
    table_frame = tk.LabelFrame(app, text="Select Table", bg="#f0f2f5")
    table_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
    table_var = tk.StringVar(value="cs")

    # ------------------- STUDENT FRAME -------------------
    student_frame = tk.Frame(app, bg="#f0f2f5")
    student_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)

    tk.Label(student_frame, text="Student Name:", bg="#f0f2f5").grid(row=0, column=0)
    student_name_entry = ttk.Entry(student_frame)
    student_name_entry.grid(row=0, column=1)

    tk.Label(student_frame, text="Roll Number:", bg="#f0f2f5").grid(row=1, column=0)
    roll_entry = ttk.Entry(student_frame)
    roll_entry.grid(row=1, column=1)

    tk.Label(student_frame, text="Age:", bg="#f0f2f5").grid(row=2, column=0)
    age_entry = ttk.Entry(student_frame)
    age_entry.grid(row=2, column=1)

    tk.Label(student_frame, text="Gender:", bg="#f0f2f5").grid(row=3, column=0)
    gender_combobox = ttk.Combobox(student_frame, values=["Male", "Female", "Other"])
    gender_combobox.grid(row=3, column=1)
    gender_combobox.set("Select Gender")

    # ------------------- LECTURER FRAME -------------------
    lecturer_frame = tk.Frame(app, bg="#f0f2f5")
    lecturer_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
    lecturer_frame.grid_remove()

    tk.Label(lecturer_frame, text="Lecturer Name:", bg="#f0f2f5").grid(row=0, column=0)
    lecturer_name_entry = ttk.Entry(lecturer_frame)
    lecturer_name_entry.grid(row=0, column=1)

    tk.Label(lecturer_frame, text="Department:", bg="#f0f2f5").grid(row=1, column=0)
    department_combobox = ttk.Combobox(
        lecturer_frame,
        values=["CS", "Math", "Physics", "Chemistry"]
    )
    department_combobox.grid(row=1, column=1)
    department_combobox.set("Select Department")

    tk.Label(lecturer_frame, text="Email:", bg="#f0f2f5").grid(row=2, column=0)
    email_entry = ttk.Entry(lecturer_frame)
    email_entry.grid(row=2, column=1)

    tk.Label(lecturer_frame, text="Phone:", bg="#f0f2f5").grid(row=3, column=0)
    phone_entry = ttk.Entry(lecturer_frame)
    phone_entry.grid(row=3, column=1)

    # ------------------- SWITCH -------------------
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

    ttk.Radiobutton(
        table_frame, text="Student (CS)",
        variable=table_var, value="cs",
        command=switch_fields
    ).pack(side="left", padx=10)

    ttk.Radiobutton(
        table_frame, text="Lecturer",
        variable=table_var, value="lecturer",
        command=switch_fields
    ).pack(side="left", padx=10)

    # ------------------- TREEVIEW -------------------
    tree_frame = tk.Frame(app)
    tree_frame.grid(row=2, column=1, rowspan=2, sticky="nsew", padx=10)

    columns_student = ("ID", "Name", "Roll", "Age", "Gender")
    columns_lecturer = ("ID", "Name", "Department", "Email", "Phone")

    tree = ttk.Treeview(tree_frame, columns=columns_student, show="headings")
    tree.pack(fill="both", expand=True)

    def setup_tree(cols):
        tree["columns"] = cols
        tree.delete(*tree.get_children())
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120, anchor="center")

    setup_tree(columns_student)

    # ------------------- LOAD DATA -------------------
    def load_data(table):
        conn = create_connection()
        if not conn:
            return
        cursor = conn.cursor()
        tree.delete(*tree.get_children())
        cursor.execute(f"SELECT * FROM {table}")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)
        conn.close()

    # ------------------- SUBMIT -------------------
    def submit_data():
        conn = create_connection()
        cursor = conn.cursor()

        if table_var.get() == "cs":
            cursor.execute(
                "INSERT INTO cs(student_name,roll_number,age,gender) VALUES(%s,%s,%s,%s)",
                (
                    student_name_entry.get(),
                    roll_entry.get(),
                    age_entry.get(),
                    gender_combobox.get()
                )
            )
        else:
            cursor.execute(
                "INSERT INTO lecturer(lecturer_name,department,email,phone) VALUES(%s,%s,%s,%s)",
                (
                    lecturer_name_entry.get(),
                    department_combobox.get(),
                    email_entry.get(),
                    phone_entry.get()
                )
            )

        conn.commit()
        conn.close()
        load_data(table_var.get())

    # ------------------- DELETE -------------------
    def delete_record():
        sel = tree.selection()
        if not sel:
            return
        rid = tree.item(sel[0])["values"][0]
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {table_var.get()} WHERE id=%s", (rid,))
        conn.commit()
        conn.close()
        load_data(table_var.get())

    # ------------------- EXPORT -------------------
    def export_excel():
        conn = create_connection()
        df = pd.read_sql(f"SELECT * FROM {table_var.get()}", conn)
        conn.close()
        df.to_excel(f"{table_var.get()}.xlsx", index=False)
        messagebox.showinfo("Export", "Excel exported")

    def export_pdf():
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_var.get()}")
        rows = cursor.fetchall()
        conn.close()

        c = canvas.Canvas(f"{table_var.get()}.pdf", pagesize=letter)
        y = 750
        for r in rows:
            c.drawString(30, y, str(r))
            y -= 20
        c.save()
        messagebox.showinfo("Export", "PDF exported")

    # ------------------- BUTTONS -------------------
    btns = tk.Frame(app, bg="#f0f2f5")
    btns.grid(row=3, column=1)

    ttk.Button(btns, text="Submit", command=submit_data).pack(side="left", padx=5)
    ttk.Button(btns, text="Delete", command=delete_record).pack(side="left", padx=5)
    ttk.Button(btns, text="Excel", command=export_excel).pack(side="left", padx=5)
    ttk.Button(btns, text="PDF", command=export_pdf).pack(side="left", padx=5)

    load_data("cs")
    app.mainloop()

# ------------------- LOGIN WINDOW -------------------
login_window = tk.Tk()
login_window.title("Login / Register")
login_window.geometry("400x250")
login_window.configure(bg="#f0f2f5")

ttk.Label(login_window, text="Username").pack()
username_entry = ttk.Entry(login_window)
username_entry.pack()

ttk.Label(login_window, text="Password").pack()
password_entry = ttk.Entry(login_window, show="*")
password_entry.pack()

ttk.Button(login_window, text="Login", command=login).pack(pady=5)
ttk.Button(login_window, text="Register", command=register).pack()

login_window.mainloop()
