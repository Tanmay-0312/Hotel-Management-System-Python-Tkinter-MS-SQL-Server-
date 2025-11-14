import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db
from decimal import Decimal
import csv, os, datetime, sys, subprocess
from pathlib import Path
from fpdf import FPDF
import traceback
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

# =============================
# 🎨 THEME SETTINGS
# =============================
PRIMARY_COLOR = "#2C3E50"
SECONDARY_COLOR = "#34495E"
ACCENT_COLOR = "#1ABC9C"
TEXT_COLOR = "#ECF0F1"
BG_COLOR = "#F8F9FA"
FONT = ("Segoe UI", 11)
SUBTITLE_FONT = ("Segoe UI", 14, "bold")

# =============================
# 🔐 LOGIN CHECK
# =============================
if len(sys.argv) <= 1:
    messagebox.showwarning("Access Denied", "Please log in as Admin first.")
    subprocess.Popen([sys.executable, "login_ui.py"])
    os._exit(0)
else:
    logged_in_admin = sys.argv[1]

# =============================
# 💾 CONNECT TO DATABASE
# =============================
try:
    conn = connect_db()
    cursor = conn.cursor()
except Exception as e:
    messagebox.showerror("Database Error", f"Failed to connect:\n{e}")
    os._exit(1)

def clean_sql_row(row):
    return [float(v) if isinstance(v, Decimal) else str(v) for v in row]

# =============================
# 🪟 MAIN WINDOW
# =============================
root = tk.Tk()
root.title(f"🏨 Hotel Admin Panel - {logged_in_admin}")
root.geometry("1150x700")
root.config(bg=BG_COLOR)

# =============================
# TOP BAR
# =============================
top_bar = tk.Frame(root, bg=ACCENT_COLOR, height=50)
top_bar.pack(side="top", fill="x")

tk.Label(top_bar,
         text=f"🍴 Hotel Management System - Logged in as: {logged_in_admin}",
         font=("Segoe UI", 16),
         bg=ACCENT_COLOR,
         fg="white").pack(side="left", padx=20)

def logout_user():
    if messagebox.askyesno("Logout", "Are you sure?"):
        root.destroy()
        subprocess.Popen([sys.executable, "login_ui.py"])
        os._exit(0)

tk.Button(top_bar, text="Logout", bg="#E74C3C", fg="white",
          font=("Segoe UI", 10, "bold"), bd=0,
          cursor="hand2", command=logout_user).pack(side="right", padx=20)

# =============================
# SIDEBAR
# =============================
sidebar = tk.Frame(root, bg=PRIMARY_COLOR, width=230)
sidebar.pack(side="left", fill="y")

tk.Label(sidebar, text="🏨 Admin Panel",
         font=("Segoe UI", 14),
         bg=PRIMARY_COLOR, fg=TEXT_COLOR).pack(pady=20)

# =============================
# SCROLLABLE MAIN FRAME
# =============================
canvas = tk.Canvas(root, bg=BG_COLOR, highlightthickness=0)
scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)

scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scroll_y.set)

canvas.pack(side="left", fill="both", expand=True)
scroll_y.pack(side="right", fill="y")

# =============================
# HELPER: CLEAR UI
# =============================
def clear_frame():
    for w in scrollable_frame.winfo_children():
        w.destroy()


# =============================
# ➕ ADD RAW MATERIAL
# =============================
def add_raw_material():
    clear_frame()
    tk.Label(scrollable_frame, text="➕ Add New Raw Material", font=SUBTITLE_FONT,
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    form = tk.Frame(scrollable_frame, bg=BG_COLOR)
    form.pack(pady=10)

    labels = ["Material Name:", "Quantity:", "Is Perishable? (1 = Yes, 0 = No):"]
    entries = []
    for lbl in labels:
        tk.Label(form, text=lbl, font=FONT, bg=BG_COLOR).pack(pady=5)
        entry = tk.Entry(form, width=40, font=FONT)
        entry.pack(pady=3)
        entries.append(entry)

    def save_material():
        try:
            name = entries[0].get().strip()
            qty = float(entries[1].get())
            perishable = int(entries[2].get())

            if not name:
                messagebox.showerror("Error", "Material name cannot be empty!")
                return

            cursor.execute("INSERT INTO Raw_Materials (Material, Quantity, Is_Perishable) VALUES (?, ?, ?)",
                           (name, qty, perishable))
            conn.commit()
            messagebox.showinfo("✅ Success", f"'{name}' added successfully!")
            add_raw_material()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add material:\n{e}")

    tk.Button(scrollable_frame, text="Add Material", bg=ACCENT_COLOR, fg="white",
              font=("Segoe UI", 12, "bold"), width=20, height=2, bd=0,
              activebackground="#16A085", cursor="hand2",
              command=save_material).pack(pady=10)


# =============================
# 🍔 ADD NEW MENU DISH
# =============================
def add_menu_dish():
    clear_frame()
    tk.Label(scrollable_frame, text="🍔 Add New Menu Dish", font=SUBTITLE_FONT,
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    form = tk.Frame(scrollable_frame, bg=BG_COLOR)
    form.pack(pady=5)

    tk.Label(form, text="Dish Name:", bg=BG_COLOR, font=FONT).pack(pady=5)
    name_entry = tk.Entry(form, width=40, font=FONT)
    name_entry.pack(pady=3)

    tk.Label(form, text="Price (₹):", bg=BG_COLOR, font=FONT).pack(pady=5)
    price_entry = tk.Entry(form, width=40, font=FONT)
    price_entry.pack(pady=3)

    tk.Label(form, text="Prep Time (min):", bg=BG_COLOR, font=FONT).pack(pady=5)
    time_entry = tk.Entry(form, width=40, font=FONT)
    time_entry.pack(pady=3)

    # Ingredients
    tk.Label(scrollable_frame, text="Select Ingredients:", font=("Segoe UI", 13, "bold"),
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)
    ingredient_frame = tk.Frame(scrollable_frame, bg=BG_COLOR)
    ingredient_frame.pack()

    cursor.execute("SELECT Material FROM Raw_Materials")
    all_materials = [row[0] for row in cursor.fetchall()]
    ingredient_rows = []

    def add_ingredient_row():
        row_frame = tk.Frame(ingredient_frame, bg=BG_COLOR)
        row_frame.pack(pady=3)
        ingredient_var = tk.StringVar()
        ingredient_menu = ttk.Combobox(row_frame, textvariable=ingredient_var,
                                       values=all_materials, width=25)
        ingredient_menu.set("Select Material")
        ingredient_menu.pack(side="left", padx=5)

        qty_entry = tk.Entry(row_frame, width=10, font=FONT)
        qty_entry.insert(0, "1")
        qty_entry.pack(side="left", padx=5)
        ingredient_rows.append((ingredient_var, qty_entry))

    add_ingredient_row()
    tk.Button(scrollable_frame, text="➕ Add Another Ingredient", bg=ACCENT_COLOR, fg="white",
              font=("Segoe UI", 10, "bold"), bd=0, cursor="hand2",
              command=add_ingredient_row).pack(pady=5)

    def save_dish():
        try:
            name = name_entry.get().strip()
            price = float(price_entry.get())
            prep_time = int(time_entry.get())

            if not name:
                messagebox.showerror("Error", "Dish name cannot be empty!")
                return

            cursor.execute("INSERT INTO Menu (Item_name, Price, Prep_Time) VALUES (?, ?, ?)",
                           (name, price, prep_time))
            conn.commit()

            # Get last inserted id (works for many DBs; adjust if you're using a different DB)
            cursor.execute("SELECT Food_id FROM Menu ORDER BY Food_id DESC")
            row = cursor.fetchone()
            food_id = row[0] if row else None

            for ing_var, qty_entry in ingredient_rows:
                mat_name = ing_var.get().strip()
                qty = qty_entry.get().strip()
                if mat_name == "Select Material" or not qty:
                    continue
                cursor.execute("SELECT Material_id FROM Raw_Materials WHERE Material = ?", (mat_name,))
                result = cursor.fetchone()
                if result:
                    mat_id = result[0]
                    cursor.execute(
                        "INSERT INTO Menu_Ingredients (Food_id, Material_id, Material_usage) VALUES (?, ?, ?)",
                        (food_id, mat_id, float(qty)))
                else:
                    messagebox.showwarning("⚠️ Missing Material",
                                           f"'{mat_name}' not found in Raw_Materials. Please add it first!")

            conn.commit()
            messagebox.showinfo("✅ Success", f"Dish '{name}' added successfully!")
            add_menu_dish()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add dish:\n{e}")

    tk.Button(scrollable_frame, text="Add Dish", bg=ACCENT_COLOR, fg="white",
              font=("Segoe UI", 12, "bold"), width=20, height=2, bd=0,
              activebackground="#16A085", cursor="hand2",
              command=save_dish).pack(pady=10)


# =============================
# 🍽 VIEW MENU & STOCK
# =============================
def show_menu():
    clear_frame()
    tk.Label(
        scrollable_frame,
        text="🍽️ Menu & Stock Overview",
        font=SUBTITLE_FONT,
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=10)

    # -------------------------
    # MENU TABLE
    # -------------------------
    tk.Label(
        scrollable_frame,
        text="📋 Menu Items",
        font=("Segoe UI", 13, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=5)

    menu_table = ttk.Treeview(
        scrollable_frame,
        columns=("ID", "Name", "Price", "Prep Time"),
        show="headings",
        height=8
    )

    for col in ("ID", "Name", "Price", "Prep Time"):
        menu_table.heading(col, text=col)
        menu_table.column(col, width=180, anchor="center")

    menu_table.pack(pady=5)

    cursor.execute("SELECT Food_id, Item_name, Price, Prep_Time FROM Menu")
    for row in cursor.fetchall():
        menu_table.insert("", "end", values=clean_sql_row(row))

    # -------------------------
    # RAW MATERIALS (STOCK) TABLE
    # -------------------------
    tk.Label(
        scrollable_frame,
        text="📦 Raw Materials / Stock",
        font=("Segoe UI", 13, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=10)

    stock_table = ttk.Treeview(
        scrollable_frame,
        columns=("ID", "Material", "Quantity", "Perishable"),
        show="headings",
        height=8
    )

    for col in ("ID", "Material", "Quantity", "Perishable"):
        stock_table.heading(col, text=col)
        stock_table.column(col, width=180, anchor="center")

    stock_table.pack(pady=5)

    cursor.execute("SELECT Material_id, Material, Quantity, Is_Perishable FROM Raw_Materials")
    rows = cursor.fetchall()

    for row in rows:
        mid, name, qty, per = row
        perishable_text = "Yes" if per == 1 else "No"
        stock_table.insert("", "end", values=(mid, name, qty, perishable_text))



# =============================
# 🛒 VIEW UPCOMING ORDERS
# =============================
def show_orders():
    clear_frame()
    tk.Label(scrollable_frame, text="📋 Upcoming Orders", font=SUBTITLE_FONT,
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    table = ttk.Treeview(scrollable_frame,
                         columns=("Order ID", "Customer", "Item", "Prep Time", "Price"),
                         show="headings", height=10)
    for col in ("Order ID", "Customer", "Item", "Prep Time", "Price"):
        table.heading(col, text=col, anchor="center")
        table.column(col, width=150, anchor="center")
    table.pack(pady=10)

    cursor.execute("""
        SELECT O.O_id, O.Customer_name, M.Item_name, M.Prep_Time, M.Price
        FROM Orders O
        JOIN Menu M ON O.Food_id = M.Food_id
        ORDER BY M.Prep_Time ASC, M.Price DESC
    """)
    for row in cursor.fetchall():
        table.insert("", "end", values=clean_sql_row(row))


# =============================
# 🍳 PROCESS ORDERS (AND SAVE TO CSV)
# =============================
def process_order():
    # Fetch only ONE order (the next one)
    cursor.execute("""
        SELECT TOP 1 
            O.O_id, O.Customer_name, O.Food_id, 
            M.Item_name, M.Price, M.Prep_Time
        FROM Orders O
        JOIN Menu M ON O.Food_id = M.Food_id
        ORDER BY M.Prep_Time ASC
    """)

    row = cursor.fetchone()

    if not row:
        messagebox.showinfo("No Orders", "No pending orders to process!")
        return

    # Unpack the row
    o_id, cust_name, food_id, item_name, price, prep_time = row

    # Save to CSV
    csv_file = Path("completed_orders.csv")
    file_exists = csv_file.exists()

    with open(csv_file, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or file.tell() == 0:
            writer.writerow(["Order_ID", "Customer", "Item", "Price", "Prep_Time", "Order_Time", "Status"])

        order_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([o_id, cust_name, item_name, price, prep_time, order_time, "Completed"])

    # Delete processed order
    cursor.execute("DELETE FROM Orders WHERE O_id = ?", (o_id,))
    conn.commit()

    # Generate bill only for this order
    generate_bill_pdf([o_id], cust_name, [(item_name, price, prep_time)])

    messagebox.showinfo("Order Processed", f"Successfully processed order #{o_id} for {cust_name}")


# =============================
# 🧾 GENERATE BILL PDF
# =============================
def generate_bill_pdf(order_ids, customer, items):
    bills_dir = Path("Bills")
    bills_dir.mkdir(exist_ok=True)
    file_path = bills_dir / f"Bill_{customer}_{'_'.join(map(str, order_ids))}.pdf"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(200, 10, "THE HOTEL - CUSTOMER BILL", ln=True, align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(200, 8, f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.cell(200, 8, f"Customer: {customer}", ln=True)
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(90, 10, "Item", border=1, align="C")
    pdf.cell(40, 10, "Prep Time", border=1, align="C")
    pdf.cell(40, 10, "Price", border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 12)
    total = 0
    for item, price, prep in items:
        pdf.cell(90, 10, str(item), border=1, align="C")
        pdf.cell(40, 10, str(prep), border=1, align="C")
        pdf.cell(40, 10, f"Rs.{float(price):.2f}", border=1, align="C")
        pdf.ln()
        total += float(price)

    pdf.cell(130, 10, "Total:", align="R")
    pdf.cell(40, 10, f"Rs.{total:.2f}", ln=True, align="R")
    pdf.output(str(file_path))
    try:
        os.startfile(file_path)
    except Exception:
        pass


# =============================
# 📊 VIEW COMPLETED ORDERS
# =============================
def show_completed_orders():
    clear_frame()
    tk.Label(scrollable_frame, text="📊 Completed Orders Report",
             font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=10)

    csv_file = Path("completed_orders.csv")
    if not csv_file.exists():
        tk.Label(scrollable_frame, text="No completed orders found.", bg=BG_COLOR, fg="red").pack(pady=20)
        return

    with open(csv_file, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        data = list(reader)

    if len(data) <= 1:
        tk.Label(scrollable_frame, text="No completed orders yet!", bg=BG_COLOR, fg="red").pack(pady=20)
        return

    headers = data[0]
    rows = data[1:]

    table = ttk.Treeview(scrollable_frame, columns=headers, show="headings", height=10)
    for col in headers:
        table.heading(col, text=col)
        table.column(col, anchor="center", width=150)
    table.pack(pady=10)

    for row in rows:
        table.insert("", "end", values=row)

    total_earnings = sum(float(r[3]) for r in rows if r[3].replace('.', '', 1).isdigit())
    tk.Label(scrollable_frame, text=f"💰 Total Earnings: ₹{total_earnings:.2f}",
             font=("Segoe UI Semibold", 12), bg=BG_COLOR, fg="green").pack(pady=10)


# =============================
# 🎛️ SIDEBAR BUTTON CREATOR
# =============================
def create_sidebar_button(text, command, color=ACCENT_COLOR):
    btn = tk.Button(sidebar, text=text, font=("Segoe UI", 11, "bold"),
                    bg=color, fg="white", bd=0, relief="flat",
                    activebackground="#16A085", cursor="hand2",
                    width=20, height=2, command=command)
    btn.pack(pady=6)


# =============================
# 📈 DASHBOARD HELPERS
# =============================
def get_dashboard_stats():
    try:
        cursor.execute("SELECT COUNT(*) FROM Orders")
        total_orders = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(Price) FROM Orders")
        total_revenue = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT M.Item_name, COUNT(O.Food_id) AS qty
            FROM Orders O
            JOIN Menu M ON M.Food_id = O.Food_id
            GROUP BY M.Item_name
            ORDER BY qty DESC
            LIMIT 1
        """)
        top_item_row = cursor.fetchone()
        top_item = f"{top_item_row[0]} ({top_item_row[1]} sold)" if top_item_row else "No orders yet"

        cursor.execute("SELECT Material FROM Raw_Materials WHERE Quantity < 10")
        low_stock = cursor.fetchall()
        low_stock_items = ", ".join(i[0] for i in low_stock) if low_stock else "None"

        return total_orders, total_revenue, top_item, low_stock_items
    except Exception as e:
        print("Dashboard stats error:", e)
        return 0, 0, "Error", "Error"


def load_summary_cards(parent):
    total_orders, total_revenue, top_item, low_stock_items = get_dashboard_stats()

    card_bg = "#FFFFFF"
    card_fg = "#2C3E50"

    row = tk.Frame(parent, bg=BG_COLOR)
    row.pack(pady=10, padx=10, fill="x")

    def make_card(title, value, color):
        frame = tk.Frame(row, bg=card_bg, bd=2, relief="ridge")
        frame.pack(side="left", padx=10, pady=5)
        tk.Label(frame, text=title, font=("Segoe UI", 12, "bold"), bg=card_bg, fg=card_fg).pack(padx=20, pady=5)
        tk.Label(frame, text=value, font=("Segoe UI", 16, "bold"), bg=card_bg, fg=color).pack(padx=20, pady=10)

    make_card("🧾 Total Orders", total_orders, "#2980B9")
    make_card("💰 Total Revenue", f"₹ {total_revenue}", "#27AE60")
    make_card("👨‍🍳 Top Selling Dish", top_item, "#8E44AD")
    make_card("📦 Low Stock Items", low_stock_items, "#C0392B")


# =============================
# 🔧 DASHBOARD (SAFE)
# =============================
def show_dashboard():
    clear_frame()

    # Dashboard Title
    tk.Label(
        scrollable_frame,
        text="📈 Hotel Performance Dashboard",
        font=SUBTITLE_FONT,
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=10)

    # Check if CSV exists
    csv_file = Path("completed_orders.csv")
    if not csv_file.exists():
        tk.Label(
            scrollable_frame,
            text="No completed orders data available.",
            bg=BG_COLOR,
            fg="red"
        ).pack(pady=20)
        return

    # --- Read Completed Orders ---
    df = pd.read_csv(csv_file)

    if df.empty:
        tk.Label(
            scrollable_frame,
            text="No data to display yet.",
            bg=BG_COLOR,
            fg="gray"
        ).pack(pady=20)
        return

    # --- Summary Statistics ---
    total_orders = len(df)
    total_revenue = df["Price"].sum() if "Price" in df.columns else 0
    top_items = df["Item"].value_counts().head(5)

    df["Order_Date"] = pd.to_datetime(df["Order_Time"], errors='coerce').dt.date
    orders_per_day = df["Order_Date"].value_counts().sort_index()

    # --- Summary Display ---
    summary_frame = tk.Frame(scrollable_frame, bg="#FFFFFF", bd=2, relief="ridge")
    summary_frame.pack(pady=15, padx=20, fill="x")

    tk.Label(
        summary_frame,
        text=f"🧾 Total Orders: {total_orders}",
        font=("Segoe UI", 13, "bold"),
        bg="#FFFFFF",
        fg=PRIMARY_COLOR
    ).pack(anchor="w", padx=20, pady=5)

    tk.Label(
        summary_frame,
        text=f"💰 Total Revenue: ₹{total_revenue:.2f}",
        font=("Segoe UI", 13, "bold"),
        bg="#FFFFFF",
        fg="#27AE60"
    ).pack(anchor="w", padx=20, pady=5)

    # --- Top 5 Dishes ---
    tk.Label(
        scrollable_frame,
        text="👨‍🍳 Top 5 Selling Dishes",
        font=("Segoe UI", 13, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=8)

    top_frame = tk.Frame(scrollable_frame, bg="#FFFFFF", bd=2, relief="ridge")
    top_frame.pack(padx=20, pady=5, fill="x")

    for item, count in top_items.items():
        tk.Label(
            top_frame,
            text=f"{item} — {count} sold",
            font=("Segoe UI", 11),
            bg="#FFFFFF",
            anchor="w"
        ).pack(fill="x", padx=15, pady=3)

    # --- Orders per Day Graph ---
    tk.Label(
        scrollable_frame,
        text="📅 Orders per Day",
        font=("Segoe UI", 13, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=10)

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(orders_per_day.index.astype(str), orders_per_day.values)
    ax.set_xlabel("Date")
    ax.set_ylabel("Orders")
    ax.set_title("Orders per Day")
    plt.xticks(rotation=45)

    chart = FigureCanvasTkAgg(fig, master=scrollable_frame)
    chart.draw()
    chart.get_tk_widget().pack(pady=10)

    # --- Sidebar Buttons ---
    buttons = [
        ("Add New Raw Material", add_raw_material),
        ("Add New Menu Dish", add_menu_dish),
        ("View Menu & Stock", show_menu),
        ("View Upcoming Orders", show_orders),
        ("Process Next Order", process_order),
        ("View Completed Orders", show_completed_orders),
        ("📊 View Dashboard", show_dashboard),
        ("Logout", logout_user)
    ]

    for text, cmd in buttons:
        color = "#E74C3C" if text == "Logout" else ACCENT_COLOR
        create_sidebar_button(text, cmd, color)


# =============================
# 📌 SIDEBAR BUTTONS
# =============================
buttons = [
    ("Add New Raw Material", add_raw_material),
    ("Add New Menu Dish", add_menu_dish),
    ("View Menu & Stock", show_menu),
    ("View Upcoming Orders", show_orders),
    ("Process Next Order", process_order),
    ("View Completed Orders", show_completed_orders),
    ("📊 View Dashboard", show_dashboard),
    ("Logout", logout_user)
]

for text, cmd in buttons:
    color = "#E74C3C" if text == "Logout" else ACCENT_COLOR
    create_sidebar_button(text, cmd, color)


# =============================
# 🚀 RUN APP
# =============================
show_menu()  # default view
root.mainloop()
