"""
School Management System - Main Entry Point
Login/Registration with role-based dashboard routing
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS, WINDOW_SIZES, ROLES
from utils import create_connection, execute_query, update_last_login, center_window, create_user, get_user_by_username, verify_password, ensure_registration_settings
import sys

# =====================================================
# AUTHENTICATION FUNCTIONS
# =====================================================

def login():
    """Handle user login"""
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    
    if not username or not password:
        messagebox.showwarning("Input Error", "Please enter username and password.")
        return
    
    # Query user by username, then verify password against stored hash
    result = get_user_by_username(username)

    if result:
        user_id = result[0]
        db_username = result[1]
        db_password_hash = result[2]
        role = result[3]

        if not verify_password(password, db_password_hash):
            password_entry.delete(0, tk.END)
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return

        update_last_login(user_id)
        messagebox.showinfo("Login Success", f"Welcome, {db_username}!")
        login_window.destroy()
        route_to_dashboard(user_id, db_username, role)
    else:
        go_register = messagebox.askyesno("Login Failed", "Invalid username or password. Would you like to create an account?")
        if go_register:
            open_register_window()
        else:
            password_entry.delete(0, tk.END)

def open_register_window():
    """Launch a separate registration window"""
    reg_win = tk.Toplevel(login_window)
    reg_win.title("Create New Account")
    reg_win.geometry("450x550")
    reg_win.configure(bg=COLORS['background'])
    center_window(reg_win, 450, 550)
    reg_win.grab_set() 
    
    r_header = tk.Frame(reg_win, bg=COLORS['success'], height=60)
    r_header.pack(fill="x")
    tk.Label(r_header, text="User Registration", bg=COLORS['success'], fg=COLORS['white'], font=FONTS['header']).pack(pady=15)
    
    r_main = tk.Frame(reg_win, bg=COLORS['background'], padx=40, pady=30)
    r_main.pack(fill="both", expand=True)
    
    tk.Label(r_main, text="Username:", bg=COLORS['background'], font=FONTS['normal']).pack(anchor="w")
    r_user = ttk.Entry(r_main, font=FONTS['normal'], width=30)
    r_user.pack(fill="x", pady=(5, 15))
    
    tk.Label(r_main, text="Password:", bg=COLORS['background'], font=FONTS['normal']).pack(anchor="w")
    r_pass = ttk.Entry(r_main, show="*", font=FONTS['normal'], width=30)
    r_pass.pack(fill="x", pady=(5, 15))
    
    tk.Label(r_main, text="Confirm Password:", bg=COLORS['background'], font=FONTS['normal']).pack(anchor="w")
    r_conf = ttk.Entry(r_main, show="*", font=FONTS['normal'], width=30)
    r_conf.pack(fill="x", pady=(5, 15))
    
    tk.Label(r_main, text="Account Type / Role:", bg=COLORS['background'], font=FONTS['normal']).pack(anchor="w")
    r_role = ttk.Combobox(r_main, values=["admin", "student", "teacher", "family"], state="readonly", font=FONTS['normal'])
    r_role.set("Select Role")
    r_role.pack(fill="x", pady=(5, 25))
    
    def handle_register():
        username = r_user.get().strip()
        password = r_pass.get().strip()
        confirm = r_conf.get().strip()
        role = r_role.get()
        
        if not username or not password or not confirm:
            messagebox.showwarning("Input Error", "All fields are required.")
            return
        
        if role == "Select Role":
            messagebox.showwarning("Input Error", "Please select your role.")
            return
            
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return
            
        if create_user(username, password, role):
            messagebox.showinfo("Registration Success", f"Account created successfully as {role}!\n\nYou can now log in.")
            reg_win.destroy()
        else:
             messagebox.showerror("Error", "Registration failed. Username might already exist.")

    tk.Button(r_main, text="REGISTER NOW", bg=COLORS['success'], fg=COLORS['white'], 
              font=FONTS['bold'], height=2, command=handle_register).pack(fill="x", pady=10)
    
    tk.Button(r_main, text="Cancel", bg=COLORS['secondary'], fg=COLORS['white'], 
              command=reg_win.destroy).pack(pady=5)

def route_to_dashboard(user_id, username, role):
    """Route user to appropriate dashboard based on role"""
    if role == ROLES['ADMIN']:
        from admin_dashboard import AdminDashboard
        AdminDashboard(user_id, username)
    elif role == ROLES['STUDENT']:
        from student_dashboard import StudentDashboard
        StudentDashboard(user_id, username)
    elif role == ROLES['TEACHER']:
        from teacher_dashboard import TeacherDashboard
        TeacherDashboard(user_id, username)
    elif role == ROLES['FAMILY']:
        from family_dashboard import FamilyDashboard
        FamilyDashboard(user_id, username)
    else:
        messagebox.showerror("Error", f"Unknown role: {role}")
        sys.exit(1)

# =====================================================
# Ensure critical DB structures exist before creating the GUI
# =====================================================
try:
    ensure_registration_settings()
except Exception:
    # If this fails, the app will show DB errors where appropriate
    pass

# =====================================================
# LOGIN WINDOW
# =====================================================

login_window = tk.Tk()
login_window.title("School Management System - Login")
login_window.configure(bg=COLORS['background'])
login_window.resizable(False, False)

# Center the window
center_window(login_window, 450, 450)

# Header
header = tk.Frame(login_window, bg=COLORS['primary'], height=80)
header.pack(fill="x")
tk.Label(
    header, 
    text="School Management System", 
    bg=COLORS['primary'], 
    fg=COLORS['white'],
    font=FONTS['header']
).pack(pady=25)

# Main frame
main_frame = tk.Frame(login_window, bg=COLORS['background'])
main_frame.pack(pady=30, padx=40, fill="both", expand=True)

# Title
tk.Label(
    main_frame,
    text="Login / Register",
    bg=COLORS['background'],
    font=FONTS['subheader']
).pack(pady=(0, 20))

# Login form
login_frame = tk.Frame(main_frame, bg=COLORS['background'])
login_frame.pack(fill="x", pady=10)

# Username
tk.Label(
    login_frame,
    text="Username:",
    bg=COLORS['background'],
    font=FONTS['normal']
).grid(row=0, column=0, sticky="w", pady=8)
username_entry = ttk.Entry(login_frame, font=FONTS['normal'], width=25)
username_entry.grid(row=0, column=1, sticky="ew", pady=8, padx=(10, 0))

# Password
tk.Label(
    login_frame,
    text="Password:",
    bg=COLORS['background'],
    font=FONTS['normal']
).grid(row=1, column=0, sticky="w", pady=8)
password_entry = ttk.Entry(login_frame, show="*", font=FONTS['normal'], width=25)
password_entry.grid(row=1, column=1, sticky="ew", pady=8, padx=(10, 0))


login_frame.columnconfigure(1, weight=1)

# Buttons
button_frame = tk.Frame(main_frame, bg=COLORS['background'])
button_frame.pack(pady=20)

login_btn = tk.Button(
    button_frame,
    text="LOGIN",
    bg=COLORS['primary'],
    fg=COLORS['white'],
    font=FONTS['bold'],
    width=20,
    height=2,
    cursor="hand2",
    command=login
)
login_btn.pack(pady=10)

# Register Link
reg_link = tk.Label(
    main_frame,
    text="Don't have an account? Create one here",
    bg=COLORS['background'],
    fg=COLORS['primary'],
    font=("Inter", 10, "underline"),
    cursor="hand2"
)
reg_link.pack(pady=10)
reg_link.bind("<Button-1>", lambda e: open_register_window())

# Footer info
tk.Label(
    main_frame,
    text="Default Admin: username='admin', password='admin1234'",
    bg=COLORS['background'],
    font=FONTS['small'],
    fg=COLORS['text_light']
).pack(pady=(10, 0))

# Bind Enter key to login
password_entry.bind('<Return>', lambda e: login())

# Focus on username entry
username_entry.focus()

login_window.mainloop()
