import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
import csv, os, sys, subprocess

# =============================
# 🎨 THEME SETTINGS
# =============================
PRIMARY_COLOR = "#2C3E50"   # Sidebar
SECONDARY_COLOR = "#34495E" # Table headers
ACCENT_COLOR = "#1ABC9C"    # Buttons
TEXT_COLOR = "#ECF0F1"      # White text
BG_COLOR = "#F8F9FA"        # Background
FONT = ("Segoe UI", 11)
SUBTITLE_FONT = ("Segoe UI Semibold", 14)

# =============================
# 🔐 LOGIN CHECK
# =============================
if len(sys.argv) <= 1:
    messagebox.showwarning("Login Required", "Please log in to access the customer portal.")
    subprocess.Popen([sys.executable, "login_ui.py"])
    os._exit(0)
else:
    logged_in_user = sys.argv[1]

# =============================
# 💾 DATABASE CONNECTION
# =============================
try:
    conn = connect_db()
    cursor = conn.cursor()
except Exception as e:
    messagebox.showerror("Database Error", f"Failed to connect to the database:\n{e}")
    os._exit(1)

# =============================
# 🪟 WINDOW SETUP
# =============================
root = tk.Tk()
root.title(f"🍽️ Customer Portal - {logged_in_user}")
root.geometry("1100x700")
root.config(bg=BG_COLOR)

# --- Top Bar ---
top_bar = tk.Frame(root, bg=ACCENT_COLOR, height=50)
top_bar.pack(side="top", fill="x")
tk.Label(top_bar, text=f"Welcome to The Hotel, {logged_in_user}!",
         font=("Segoe UI Semibold", 16), bg=ACCENT_COLOR, fg="white").pack(pady=10)

# --- Sidebar ---
sidebar = tk.Frame(root, bg=PRIMARY_COLOR, width=230)
sidebar.pack(side="left", fill="y")

tk.Label(sidebar, text="🧑 Customer Menu", font=("Segoe UI Semibold", 14),
         bg=PRIMARY_COLOR, fg=TEXT_COLOR).pack(pady=20)

# --- Main Content ---
canvas = tk.Canvas(root, bg=BG_COLOR, highlightthickness=0)
scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
content_frame = tk.Frame(canvas, bg=BG_COLOR)
content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=content_frame, anchor="nw")
canvas.configure(yscrollcommand=scroll_y.set)
canvas.pack(side="left", fill="both", expand=True)
scroll_y.pack(side="right", fill="y")

# =============================
# 🌈 STYLING TABLES
# =============================
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview",
                background="white",
                fieldbackground="white",
                rowheight=25,
                font=("Segoe UI", 10))
style.configure("Treeview.Heading",
                background=SECONDARY_COLOR,
                foreground="white",
                font=("Segoe UI Semibold", 11))
style.map("Treeview", background=[("selected", ACCENT_COLOR)])

# =============================
# 🧹 CLEAR FRAME HELPER
# =============================
def clear_frame():
    for widget in content_frame.winfo_children():
        widget.destroy()

# ============================================================
# 🍴 VIEW MENU
# ============================================================
def view_menu():
    clear_frame()
    tk.Label(content_frame, text="🍴 Our Menu", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    cols = ("ID", "Item Name", "Price (₹)", "Prep Time (min)")
    menu_table = ttk.Treeview(content_frame, columns=cols, show="headings", height=15)
    for col in cols:
        menu_table.heading(col, text=col, anchor="center")
        menu_table.column(col, width=200, anchor="center")
    menu_table.pack(pady=10, padx=40, fill="x")

    cursor.execute("SELECT Food_id, Item_name, Price, Prep_Time FROM Menu")
    for row in cursor.fetchall():
        row = [float(v) if isinstance(v, Decimal) else str(v) for v in row]
        menu_table.insert("", "end", values=row)

# ============================================================
# 🛒 PLACE ORDER
# ============================================================
def place_order():
    clear_frame()
    tk.Label(content_frame, text="🛍️ Place Your Order", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)
    tk.Label(content_frame, text=f"Logged in as: {logged_in_user}", bg=BG_COLOR, fg="green",
             font=("Segoe UI", 11, "italic")).pack(pady=3)

    # 🛒 --- CART SECTION ---
    tk.Label(content_frame, text="Your Cart", font=("Segoe UI", 14, "bold"),
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=(15, 5))

    cart_frame = tk.Frame(content_frame, bg="#FFFFFF", bd=2, relief="ridge")
    cart_frame.pack(pady=5, padx=60, fill="x")

    cart_scrollbar = ttk.Scrollbar(cart_frame, orient="vertical")
    cart_scrollbar.pack(side="right", fill="y")

    cart_table = ttk.Treeview(cart_frame, columns=("Item", "Qty", "Price"), show="headings", height=10,
                              yscrollcommand=cart_scrollbar.set)
    for col in ("Item", "Qty", "Price"):
        cart_table.heading(col, text=col)
        cart_table.column(col, width=150, anchor="center")
    cart_table.pack(side="left", fill="x", expand=True)
    cart_scrollbar.config(command=cart_table.yview)

    cart = {}  # item_name: [food_id, price, quantity]
    total_label = tk.Label(content_frame, text="Total: ₹0.00", font=("Segoe UI", 12, "bold"),
                           bg=BG_COLOR, fg="#1E8449")
    total_label.pack(pady=8)

    def update_cart_table():
        for item in cart_table.get_children():
            cart_table.delete(item)
        total = 0
        for name, (fid, price, qty) in cart.items():
            subtotal = price * qty
            total += subtotal
            cart_table.insert("", "end", values=(name, qty, f"{subtotal:.2f}"))
        total_label.config(text=f"Total: ₹{total:.2f}")

    def add_to_cart(item_name, price, food_id):
        if item_name in cart:
            cart[item_name][2] += 1
        else:
            cart[item_name] = [food_id, price, 1]
        update_cart_table()

    def remove_from_cart(item_name):
        if item_name in cart:
            cart[item_name][2] -= 1
            if cart[item_name][2] <= 0:
                del cart[item_name]
        update_cart_table()

    # --- AVAILABLE MENU ---
    tk.Label(content_frame, text="🍴 Available Menu", font=("Segoe UI", 14, "bold"),
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=15)

    menu_container = tk.Frame(content_frame, bg="#FFFFFF")
    menu_container.pack(pady=5, padx=50, fill="both", expand=True)

    menu_canvas = tk.Canvas(menu_container, bg="#FFFFFF", highlightthickness=0)
    scrollbar = tk.Scrollbar(menu_container, orient="vertical", command=menu_canvas.yview)
    menu_frame = tk.Frame(menu_canvas, bg="#FFFFFF")
    menu_frame.bind("<Configure>", lambda e: menu_canvas.configure(scrollregion=menu_canvas.bbox("all")))
    menu_canvas.create_window((0, 0), window=menu_frame, anchor="nw")
    menu_canvas.configure(yscrollcommand=scrollbar.set)
    menu_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    cursor.execute("SELECT Food_id, Item_name, Price, Prep_Time FROM Menu")
    for food_id, item_name, price, prep_time in cursor.fetchall():
        row = tk.Frame(menu_frame, bg="#FFFFFF")
        row.pack(fill="x", padx=10, pady=5)

        tk.Label(row, text=item_name, font=("Segoe UI", 12, "bold"),
                 bg="#FFFFFF", anchor="w", width=20).grid(row=0, column=0, sticky="w")
        tk.Label(row, text=f"₹{float(price):.2f}", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="#16A085", width=10).grid(row=0, column=1)
        tk.Label(row, text=f"⏱ {prep_time} min", font=("Segoe UI", 10),
                 bg="#FFFFFF", fg="gray", width=12).grid(row=0, column=2)

        tk.Button(row, text="➕ Add", bg="#27AE60", fg="white",
                  font=("Segoe UI", 9, "bold"), bd=0, width=10,
                  command=lambda n=item_name, p=float(price), f=food_id: add_to_cart(n, p, f)).grid(row=0, column=3, padx=10)
        tk.Button(row, text="➖ Remove", bg="#E74C3C", fg="white",
                  font=("Segoe UI", 9, "bold"), bd=0, width=10,
                  command=lambda n=item_name: remove_from_cart(n)).grid(row=0, column=4, padx=(5, 25))
        row.grid_columnconfigure(0, weight=1)

    def confirm_order():
        if not cart:
            messagebox.showwarning("Empty Cart", "Your cart is empty!")
            return
        confirm = messagebox.askyesno("Confirm Order", "Do you want to place this order?")
        if not confirm:
            return

        for name, (fid, price, qty) in cart.items():
            for _ in range(qty):
                cursor.execute("INSERT INTO Orders (Customer_name, Food_id) VALUES (?, ?)", (logged_in_user, fid))
        conn.commit()
        total = sum(price * qty for _, (fid, price, qty) in cart.items())
        messagebox.showinfo("✅ Order Placed",
                            f"Thank you, {logged_in_user}!\nYou ordered {len(cart)} items.\nTotal: ₹{total:.2f}")
        view_orders()

    btn_frame = tk.Frame(content_frame, bg=BG_COLOR)
    btn_frame.pack(pady=25)
    tk.Button(btn_frame, text="✅ Confirm Order", bg="green", fg="white",
              font=("Segoe UI", 11, "bold"), width=22, height=1,
              command=confirm_order).grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="❌ Cancel", bg="#E74C3C", fg="white",
              font=("Segoe UI", 11, "bold"), width=22, height=1,
              command=view_menu).grid(row=0, column=1, padx=10)

# ============================================================
# 📋 VIEW ACTIVE ORDERS
# ============================================================
def view_orders():
    clear_frame()
    tk.Label(content_frame, text="🧾 Your Active Orders", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    cursor.execute("""
        SELECT O.O_id, M.Item_name, M.Price, O.Order_time
        FROM Orders O
        JOIN Menu M ON O.Food_id = M.Food_id
        WHERE O.Customer_name = ?
        ORDER BY O.Order_time DESC;
    """, (logged_in_user,))
    orders = cursor.fetchall()

    if not orders:
        tk.Label(content_frame, text="No active orders yet.", bg=BG_COLOR, fg="gray").pack(pady=20)
        return

    cols = ("Order ID", "Item", "Price (₹)", "Order Time")
    order_table = ttk.Treeview(content_frame, columns=cols, show="headings", height=10)
    for col in cols:
        order_table.heading(col, text=col, anchor="center")
        order_table.column(col, width=180, anchor="center")
    order_table.pack(pady=10)

    for row in orders:
        order_table.insert("", "end", values=[str(x) for x in row])

# ============================================================
# 📜 ORDER HISTORY
# ============================================================
def view_order_history():
    clear_frame()
    tk.Label(content_frame, text=f"📜 Order History for {logged_in_user}", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    file_path = Path("completed_orders.csv")
    if not file_path.exists():
        tk.Label(content_frame, text="No order history found.", bg=BG_COLOR, fg="red").pack(pady=20)
        return

    with open(file_path, "r", encoding="utf-8") as file:
        data = list(csv.DictReader(file))

    if not data:
        tk.Label(content_frame, text="No completed orders yet.", bg=BG_COLOR, fg="red").pack(pady=20)
        return

    recent_cutoff = datetime.now() - timedelta(days=7)
    recent_orders = []
    old_orders = []

    for row in data:
        if row["Customer"].lower() == logged_in_user.lower():
            try:
                order_time = datetime.strptime(row.get("Order_Time", ""), "%Y-%m-%d %H:%M:%S")
            except:
                continue
            (recent_orders if order_time >= recent_cutoff else old_orders).append(row)

    def render_table(title, color, rows):
        if not rows: return
        tk.Label(content_frame, text=title, font=("Segoe UI", 13, "bold"), bg=BG_COLOR, fg=color).pack(pady=8)
        cols = ["Order_ID", "Item", "Price", "Prep_Time", "Order_Time", "Status"]
        table = ttk.Treeview(content_frame, columns=cols, show="headings", height=5)
        for col in cols:
            table.heading(col, text=col, anchor="center")
            table.column(col, width=130, anchor="center")
        table.pack(pady=5)
        for r in rows:
            table.insert("", "end", values=[r[c] for c in cols])

    render_table("🕒 Recent Orders (Last 7 Days)", "#27AE60", recent_orders)
    render_table("📦 Older Orders", "#8E44AD", old_orders)

# ============================================================
# 🚪 LOGOUT & EXIT
# ============================================================
def logout_user():
    confirm = messagebox.askyesno("Logout", "Are you sure you want to log out?")
    if confirm:
        root.destroy()
        subprocess.Popen([sys.executable, "login_ui.py"])
        os._exit(0)

def exit_app():
    root.destroy()

# ============================================================
# 🎛️ SIDEBAR BUTTONS
# ============================================================
def create_sidebar_button(text, command, color=ACCENT_COLOR):
    btn = tk.Button(sidebar, text=text, font=("Segoe UI", 11, "bold"),
                    bg=color, fg="white", bd=0, relief="flat",
                    activebackground="#16A085", cursor="hand2",
                    width=20, height=2, command=command)
    btn.pack(pady=6)

buttons = [
    ("View Menu", view_menu),
    ("Place Order", place_order),
    ("My Active Orders", view_orders),
    ("Order History", view_order_history),
    ("Logout", logout_user),
    ("Exit", exit_app)
]
for text, cmd in buttons:
    color = "#E74C3C" if text == "Exit" else ACCENT_COLOR
    create_sidebar_button(text, cmd, color)

# Default view
view_menu()

# ============================================================
# 🚀 RUN APP
# ============================================================
root.mainloop()
