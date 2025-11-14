import tkinter as tk
from tkinter import messagebox, ttk
import subprocess, sys, os
from database import connect_db
import bcrypt

# =============================
# 🎨 THEME SETTINGS
# =============================
PRIMARY_COLOR = "#2C3E50"   # Dark blue
ACCENT_COLOR = "#1ABC9C"    # Turquoise
TEXT_COLOR = "#ECF0F1"      # White
BG_COLOR = "#F8F9FA"        # Background
FONT = ("Segoe UI", 11)
TITLE_FONT = ("Segoe UI Semibold", 18)

# =============================
# 💾 DATABASE CONNECTION
# =============================
conn = connect_db()
cursor = conn.cursor()

# =============================
# 🪟 WINDOW SETUP
# =============================
root = tk.Tk()
root.title("🔐 Hotel Management System - Login")
root.geometry("450x500")
root.config(bg=BG_COLOR)
root.resizable(False, False)

# =============================
# 🌟 HEADER
# =============================
tk.Label(root, text="🍴 The Hotel Management System", font=TITLE_FONT,
         fg=PRIMARY_COLOR, bg=BG_COLOR).pack(pady=30)

# =============================
# 🧾 LOGIN FRAME
# =============================
login_frame = tk.Frame(root, bg="#FFFFFF", bd=2, relief="ridge")
login_frame.pack(pady=20, padx=30, fill="both", expand=False)

tk.Label(login_frame, text="Username:", font=FONT, bg="#FFFFFF").pack(pady=(20, 5))
username_entry = tk.Entry(login_frame, font=FONT, width=30, bd=1, relief="solid")
username_entry.pack(pady=5)

tk.Label(login_frame, text="Password:", font=FONT, bg="#FFFFFF").pack(pady=(15, 5))
password_entry = tk.Entry(login_frame, font=FONT, width=30, bd=1, relief="solid", show="*")
password_entry.pack(pady=5)

tk.Label(login_frame, text="Role:", font=FONT, bg="#FFFFFF").pack(pady=(15, 5))
role_var = tk.StringVar(value="customer")
role_dropdown = ttk.Combobox(login_frame, textvariable=role_var, values=["admin", "customer"], state="readonly", width=28)
role_dropdown.pack(pady=5)

# =============================
# 🚪 LOGIN FUNCTION
# =============================
def login_user():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_var.get().lower()

    if not username or not password:
        messagebox.showerror("Error", "Please fill all fields.")
        return

    cursor.execute("SELECT password, role FROM Users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if user:
        stored_hash, db_role = user
        if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
            db_role = db_role.lower()
            if db_role == role:
                messagebox.showinfo("Login Successful", f"Welcome, {username}!")
                root.destroy()

                # Absolute path fix (unchanged)
                admin_path = os.path.join(os.path.dirname(__file__), "Hotel_ui.py")
                customer_path = os.path.join(os.path.dirname(__file__), "Customer_ui.py")

                if role == "admin":
                    subprocess.Popen([sys.executable, admin_path, username])
                else:
                    subprocess.Popen([sys.executable, customer_path, username])
            else:
                messagebox.showerror("Role Mismatch", f"This account is registered as '{db_role}', not '{role}'.")
        else:
            messagebox.showerror("Login Failed", "Incorrect password.")
    else:
        messagebox.showerror("Login Failed", "User not found.")


# =============================
# 🧑 REGISTER FUNCTION
# =============================
def signup_user():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_var.get().lower()

    if not username or not password:
        messagebox.showerror("Error", "Please fill all fields.")
        return

    # ✅ Check if user already exists
    cursor.execute("SELECT * FROM Users WHERE username = ?", (username,))
    if cursor.fetchone():
        messagebox.showerror("Error", "Username already exists.")
        return

    # ✅ Hash password before saving
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    cursor.execute("INSERT INTO Users (username, password, role) VALUES (?, ?, ?)",
                   (username, hashed_pw, role))
    conn.commit()
    messagebox.showinfo("Success", f"Account created successfully for {role.title()} '{username}'!")


# =============================
# 🔘 BUTTONS
# =============================
btn_frame = tk.Frame(login_frame, bg="#FFFFFF")
btn_frame.pack(pady=25)

tk.Button(
    btn_frame, text="🔐 Login", bg=ACCENT_COLOR, fg="white", font=("Segoe UI Semibold", 11),
    width=12, height=1, bd=0, relief="flat", cursor="hand2",
    command=login_user
).grid(row=0, column=0, padx=10)

tk.Button(
    btn_frame, text="📝 Sign Up", bg=PRIMARY_COLOR, fg="white", font=("Segoe UI Semibold", 11),
    width=12, height=1, bd=0, relief="flat", cursor="hand2",
    command=signup_user
).grid(row=0, column=1, padx=10)

# =============================
# 🚀 START APP
# =============================
root.mainloop()

