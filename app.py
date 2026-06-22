import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import mysql.connector
import bcrypt
import os, shutil
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table

# ================= MYSQL CONFIG =================
DB = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "school",
    "port": 3307,
    "charset": "utf8mb4",
    "collation": "utf8mb4_general_ci"
}

def db():
    return mysql.connector.connect(**DB)

# ================= THEMES =================
DARK = {"bg":"#1e1e1e","fg":"#ffffff","entry":"#3c3c3c","btn":"#007acc"}
LIGHT = {"bg":"#f5f5f5","fg":"#000000","entry":"#ffffff","btn":"#0e639c"}
theme = DARK

def apply_theme(win):
    win.configure(bg=theme["bg"])
    for w in win.winfo_children():
        try:
            w.configure(bg=theme["bg"], fg=theme["fg"])
        except:
            pass

def toggle_theme(app):
    global theme
    theme = LIGHT if theme == DARK else DARK
    apply_theme(app)

# ================= FILE UPLOAD =================
def upload(folder):
    f = filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg")])
    if not f:
        return ""
    os.makedirs(folder, exist_ok=True)
    dest = os.path.join(folder, os.path.basename(f))
    shutil.copy(f, dest)
    return dest

# ================= LOGIN =================
def login():
    con = db()
    cur = con.cursor()
    cur.execute("SELECT password FROM users WHERE username=%s", (user.get(),))
    row = cur.fetchone()
    con.close()

    if row and bcrypt.checkpw(pwd.get().encode(), row[0].encode()):
        login_win.destroy()
        dashboard()
    else:
        messagebox.showerror("Error","Invalid login")

def register():
    hashed = bcrypt.hashpw(pwd.get().encode(), bcrypt.gensalt()).decode()
    con = db()
    cur = con.cursor()
    cur.execute(
        "INSERT INTO users(username,password,role) VALUES(%s,%s,%s)",
        (user.get(), hashed, role.get())
    )
    con.commit()
    con.close()
    messagebox.showinfo("Success","User registered")

# ================= DASHBOARD =================
def dashboard():
    app = tk.Tk()
    app.title("Student & Lecturer Management System (MySQL)")
    app.geometry("1200x650")
    apply_theme(app)

    # -------- FORM --------
    form = tk.Frame(app)
    form.pack(pady=10)

    tk.Label(form,text="Name").grid(row=0,column=0)
    name = tk.Entry(form,width=25)
    name.grid(row=0,column=1)

    tk.Label(form,text="Roll No").grid(row=1,column=0)
    roll = tk.Entry(form,width=25)
    roll.grid(row=1,column=1)

    tk.Label(form,text="Age").grid(row=2,column=0)
    age = tk.Entry(form,width=25)
    age.grid(row=2,column=1)

    tk.Label(form,text="Gender").grid(row=3,column=0)
    gender = ttk.Combobox(form,values=["Male","Female"])
    gender.grid(row=3,column=1)

    tk.Label(form,text="Department").grid(row=1,column=2)
    dept = tk.Entry(form,width=25)
    dept.grid(row=1,column=3)

    tk.Label(form,text="Email").grid(row=2,column=2)
    email = tk.Entry(form,width=25)
    email.grid(row=2,column=3)

    tk.Label(form,text="Phone").grid(row=3,column=2)
    phone = tk.Entry(form,width=25)
    phone.grid(row=3,column=3)

    # -------- TREEVIEW --------
    tree = ttk.Treeview(app,columns=("a","b","c","d"),show="tree headings")
    tree.pack(fill="both",expand=True,padx=10,pady=10)

    images = []
    current_table = "cs"

    def load(table):
        nonlocal current_table
        current_table = table

        con = db()
        cur = con.cursor()
        cur.execute(f"SELECT * FROM {table}")
        rows = cur.fetchall()
        con.close()

        tree.delete(*tree.get_children())
        images.clear()

        for r in rows:
            img=""
            if r[-1] and os.path.exists(r[-1]):
                im = Image.open(r[-1]).resize((40,40))
                img = ImageTk.PhotoImage(im)
                images.append(img)
            tree.insert("", "end", iid=r[0], image=img, values=r[1:-1])

    def add_student():
        pic = upload("uploads/students")
        con = db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO cs(student_name,roll_number,age,gender,profile_pic) "
            "VALUES(%s,%s,%s,%s,%s)",
            (name.get(),roll.get(),age.get(),gender.get(),pic)
        )
        con.commit()
        con.close()
        load("cs")

    def add_lecturer():
        pic = upload("uploads/lecturers")
        con = db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO lecturer(lecturer_name,department,email,phone,profile_pic) "
            "VALUES(%s,%s,%s,%s,%s)",
            (name.get(),dept.get(),email.get(),phone.get(),pic)
        )
        con.commit()
        con.close()
        load("lecturer")

    def delete():
        sel = tree.selection()
        if not sel: return
        con = db()
        cur = con.cursor()
        cur.execute(f"DELETE FROM {current_table} WHERE id=%s",(sel[0],))
        con.commit()
        con.close()
        load(current_table)

    def export_excel():
        con = db()
        df = pd.read_sql(f"SELECT * FROM {current_table}", con)
        df.to_excel(f"{current_table}.xlsx", index=False)
        con.close()
        messagebox.showinfo("Export","Excel exported")

    def export_pdf():
        con = db()
        cur = con.cursor()
        cur.execute(f"SELECT * FROM {current_table}")
        data = [list(i) for i in cur.fetchall()]
        con.close()
        pdf = SimpleDocTemplate(f"{current_table}.pdf")
        pdf.build([Table(data)])
        messagebox.showinfo("Export","PDF exported")

    # -------- BUTTONS --------
    btn = tk.Frame(app)
    btn.pack(pady=5)

    tk.Button(btn,text="Add Student",command=add_student).pack(side="left",padx=5)
    tk.Button(btn,text="Add Lecturer",command=add_lecturer).pack(side="left",padx=5)
    tk.Button(btn,text="Delete",command=delete).pack(side="left",padx=5)
    tk.Button(btn,text="Students",command=lambda:load("cs")).pack(side="left",padx=5)
    tk.Button(btn,text="Lecturers",command=lambda:load("lecturer")).pack(side="left",padx=5)
    tk.Button(btn,text="Excel",command=export_excel).pack(side="left",padx=5)
    tk.Button(btn,text="PDF",command=export_pdf).pack(side="left",padx=5)
    tk.Button(btn,text="Toggle Theme",command=lambda:toggle_theme(app)).pack(side="left",padx=5)

    load("cs")
    app.mainloop()

# ================= LOGIN WINDOW =================
login_win = tk.Tk()
login_win.title("Login")
login_win.geometry("400x300")
apply_theme(login_win)

tk.Label(login_win,text="Username").pack()
user = tk.Entry(login_win)
user.pack()

tk.Label(login_win,text="Password").pack()
pwd = tk.Entry(login_win,show="*")
pwd.pack()

role = ttk.Combobox(login_win,values=["admin","student","lecturer"])
role.pack()

tk.Button(login_win,text="Login",command=login).pack(pady=5)
tk.Button(login_win,text="Register",command=register).pack()

login_win.mainloop()
