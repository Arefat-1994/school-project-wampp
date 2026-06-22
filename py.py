import mysql.connector
from mysql.connector import Error
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from PIL import Image, ImageTk
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os, shutil

# ================= DATABASE CONFIG =================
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

# ================= FILE UPLOAD =================
def upload_image(folder):
    file = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
    if not file:
        return ""
    os.makedirs(folder, exist_ok=True)
    dest = os.path.join(folder, os.path.basename(file))
    shutil.copy(file, dest)
    return dest

# ================= LOGIN / REGISTER =================
def login():
    user = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_var.get()
    if not user or not password or not role:
        messagebox.showwarning("Input Error", "Enter username, password, and role.")
        return

    conn = create_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role=%s",
                   (user, password, role))
    result = cursor.fetchone()
    conn.close()
    if result:
        messagebox.showinfo("Login Success", f"Welcome {role} {user}!")
        login_window.destroy()
        open_main_app()
    else:
        messagebox.showerror("Login Failed", "Invalid credentials.")

def register():
    user = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_var.get()
    if not user or not password or not role:
        messagebox.showwarning("Input Error", "Enter username, password, and role.")
        return

    conn = create_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users(username,password,role) VALUES(%s,%s,%s)",
                       (user, password, role))
        conn.commit()
        messagebox.showinfo("Success", "User registered successfully!")
    except Error as e:
        conn.rollback()
        messagebox.showerror("Error", f"Failed to register:\n{e}")
    finally:
        cursor.close()
        conn.close()

# ================= MAIN APP =================
def open_main_app():
    app = tk.Tk()
    app.title("Student & Lecturer Management")
    app.geometry("1100x600")
    app.minsize(900,500)
    app.configure(bg="#f0f2f5")

    images = []

    # ---------------- TREEVIEW ----------------
    tree_frame = tk.Frame(app)
    tree_frame.grid(row=2,column=1,rowspan=2,sticky="nsew", padx=10,pady=5)

    columns_student = ("ID","Name","Roll","Age","Gender","Profile")
    columns_lecturer = ("ID","Name","Department","Email","Phone","Profile")

    tree = ttk.Treeview(tree_frame, columns=columns_student, show="headings")
    tree.pack(fill="both", expand=True)

    tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    tree_scroll.pack(side="right", fill="y")

    def setup_tree(cols):
        tree["columns"] = cols
        tree.delete(*tree.get_children())
        for c in cols:
            tree.heading(c,text=c)
            tree.column(c,width=120,anchor="center")

    setup_tree(columns_student)

    # ---------------- STUDENT FRAME ----------------
    student_frame = tk.Frame(app, bg="#f0f2f5")
    student_frame.grid(row=2,column=0,sticky="nsew", padx=10,pady=5)

    tk.Label(student_frame,text="Name:", bg="#f0f2f5").grid(row=0,column=0,sticky="w")
    student_name_entry = ttk.Entry(student_frame)
    student_name_entry.grid(row=0,column=1)

    tk.Label(student_frame,text="Roll No:", bg="#f0f2f5").grid(row=1,column=0,sticky="w")
    roll_entry = ttk.Entry(student_frame)
    roll_entry.grid(row=1,column=1)

    tk.Label(student_frame,text="Age:", bg="#f0f2f5").grid(row=2,column=0,sticky="w")
    age_entry = ttk.Entry(student_frame)
    age_entry.grid(row=2,column=1)

    tk.Label(student_frame,text="Gender:", bg="#f0f2f5").grid(row=3,column=0,sticky="w")
    gender_combobox = ttk.Combobox(student_frame, values=["Male","Female","Other"])
    gender_combobox.grid(row=3,column=1)
    gender_combobox.set("Select Gender")

    profile_path = tk.StringVar()
    def browse_student_pic():
        path = upload_image("student_images")
        profile_path.set(path)
    tk.Button(student_frame,text="Upload Profile",command=browse_student_pic).grid(row=4,column=0,columnspan=2,pady=5)

    # ---------------- LECTURER FRAME ----------------
    lecturer_frame = tk.Frame(app, bg="#f0f2f5")
    lecturer_frame.grid(row=2,column=0,sticky="nsew", padx=10,pady=5)
    lecturer_frame.grid_remove()

    tk.Label(lecturer_frame,text="Name:", bg="#f0f2f5").grid(row=0,column=0,sticky="w")
    lecturer_name_entry = ttk.Entry(lecturer_frame)
    lecturer_name_entry.grid(row=0,column=1)

    tk.Label(lecturer_frame,text="Department:", bg="#f0f2f5").grid(row=1,column=0,sticky="w")
    department_combobox = ttk.Combobox(lecturer_frame,values=["CS","Math","Physics","Chemistry"])
    department_combobox.grid(row=1,column=1)
    department_combobox.set("Select Department")

    tk.Label(lecturer_frame,text="Email:", bg="#f0f2f5").grid(row=2,column=0,sticky="w")
    email_entry = ttk.Entry(lecturer_frame)
    email_entry.grid(row=2,column=1)

    tk.Label(lecturer_frame,text="Phone:", bg="#f0f2f5").grid(row=3,column=0,sticky="w")
    phone_entry = ttk.Entry(lecturer_frame)
    phone_entry.grid(row=3,column=1)

    lecturer_profile = tk.StringVar()
    def browse_lecturer_pic():
        path = upload_image("lecturer_images")
        lecturer_profile.set(path)
    tk.Button(lecturer_frame,text="Upload Profile",command=browse_lecturer_pic).grid(row=4,column=0,columnspan=2,pady=5)

    # ---------------- SWITCH ----------------
    table_var = tk.StringVar(value="cs")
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

    switch_frame = tk.Frame(app,bg="#f0f2f5")
    switch_frame.grid(row=1,column=0,sticky="ew", padx=10,pady=5)
    ttk.Radiobutton(switch_frame,text="Student",variable=table_var,value="cs",command=switch_fields).pack(side="left", padx=5)
    ttk.Radiobutton(switch_frame,text="Lecturer",variable=table_var,value="lecturer",command=switch_fields).pack(side="left", padx=5)

    # ---------------- LOAD DATA ----------------
    def load_data(table):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        tree.delete(*tree.get_children())
        try:
            cursor.execute(f"SELECT * FROM {table}")
            for r in cursor.fetchall():
                tree.insert("", "end", values=r)
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cursor.close()
            conn.close()

    # ---------------- SUBMIT ----------------
    def submit_data():
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
            if table_var.get()=="cs":
                cursor.execute("INSERT INTO cs(student_name,roll_number,age,gender,profile_pic) VALUES(%s,%s,%s,%s,%s)",
                               (student_name_entry.get(),roll_entry.get(),age_entry.get(),gender_combobox.get(),profile_path.get()))
                student_name_entry.delete(0,tk.END)
                roll_entry.delete(0,tk.END)
                age_entry.delete(0,tk.END)
                gender_combobox.set("Select Gender")
                profile_path.set("")
            else:
                cursor.execute("INSERT INTO lecturer(lecturer_name,department,email,phone,profile_pic) VALUES(%s,%s,%s,%s,%s)",
                               (lecturer_name_entry.get(),department_combobox.get(),email_entry.get(),phone_entry.get(),lecturer_profile.get()))
                lecturer_name_entry.delete(0,tk.END)
                department_combobox.set("Select Department")
                email_entry.delete(0,tk.END)
                phone_entry.delete(0,tk.END)
                lecturer_profile.set("")
            conn.commit()
            load_data(table_var.get())
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", str(e))
        finally:
            cursor.close()
            conn.close()

    # ---------------- BUTTONS ----------------
    btn_frame = tk.Frame(app,bg="#f0f2f5")
    btn_frame.grid(row=3,column=1,pady=5)
    ttk.Button(btn_frame,text="Submit",command=submit_data).pack(side="left", padx=5)
    ttk.Button(btn_frame,text="Delete",command=lambda: delete_record()).pack(side="left", padx=5)
    ttk.Button(btn_frame,text="Export Excel",command=lambda: export_excel()).pack(side="left", padx=5)
    ttk.Button(btn_frame,text="Export PDF",command=lambda: export_pdf()).pack(side="left", padx=5)

    # ---------------- DELETE ----------------
    def delete_record():
        sel = tree.selection()
        if not sel: return
        rid = tree.item(sel[0])["values"][0]
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {table_var.get()} WHERE id=%s",(rid,))
        conn.commit()
        cursor.close()
        conn.close()
        load_data(table_var.get())

    # ---------------- EXPORT EXCEL / PDF ----------------
    def export_excel():
        conn = create_connection()
        df = pd.read_sql(f"SELECT * FROM {table_var.get()}", conn)
        conn.close()
        path = filedialog.asksaveasfilename(defaultextension=".xlsx")
        if path: df.to_excel(path,index=False); messagebox.showinfo("Excel","Exported")

    def export_pdf():
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_var.get()}")
        rows = cursor.fetchall()
        conn.close()
        path = filedialog.asksaveasfilename(defaultextension=".pdf")
        if path:
            c = canvas.Canvas(path,pagesize=letter)
            y = 750
            for r in rows:
                c.drawString(30,y,str(r))
                y -= 20
            c.save()
            messagebox.showinfo("PDF","Exported")

    load_data("cs")
    app.mainloop()

# ================= LOGIN WINDOW =================
login_window = tk.Tk()
login_window.title("Login / Register")
login_window.geometry("400x300")
login_window.configure(bg="#f0f2f5")

tk.Label(login_window,text="Username").pack(pady=5)
username_entry = ttk.Entry(login_window)
username_entry.pack()

tk.Label(login_window,text="Password").pack(pady=5)
password_entry = ttk.Entry(login_window, show="*")
password_entry.pack()

role_var = tk.StringVar(value="student")
tk.Radiobutton(login_window,text="Student",variable=role_var,value="student").pack()
tk.Radiobutton(login_window,text="Lecturer",variable=role_var,value="lecturer").pack()

ttk.Button(login_window,text="Login",command=login).pack(pady=5)
ttk.Button(login_window,text="Register",command=register).pack()

login_window.mainloop()
