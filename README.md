# Hotel-Management-System-Python-Tkinter-MS-SQL-Server-
The Hotel Management System is a Python desktop application built using Tkinter and MS SQL Server to simplify hotel and restaurant operations. It provides tools for managing menu items, raw material inventory, and customer food orders while automatically generating PDF bills. Completed orders are saved to a CSV file for reporting and analytics.



# 🏨 Hotel Management System (Python + Tkinter + MS SQL Server)

This is a desktop-based Hotel/Restaurant Management application built using **Python Tkinter** for GUI and **MS SQL Server** as the backend. It helps manage raw materials, menu items, customer orders, billing, and daily performance analytics using visual dashboards.

---

## ⚙️ Project Setup Guide (Step-By-Step)

### **1️⃣ Install Requirements**
Before running the project, install:

- **Python 3.x**
- **MS SQL Server** (Express or full edition)
- **SQL Server Management Studio (SSMS)**

Install required Python libraries:
```bash
pip install pyodbc pandas matplotlib fpdf
2️⃣ Download the Project
Download or clone this repository.

Extract the folder (e.g. HotelManagementSystem).

3️⃣ Import SQL Database Schema
Inside the repository, locate the SQL schema file:

pgsql
Copy code
hotel_schema.sql
Import into SQL Server Management Studio (SSMS)
Open SSMS

Click Connect to your SQL Server instance

Go to File → Open → File

Select hotel_schema.sql

Press Execute (or F5) to create:

Hotel_Inventory database

All required tables:
Raw_Materials, Menu, Menu_Ingredients, Orders

4️⃣ Configure Database Connection
Open the file:

pgsql
Copy code
database.py
Update the server name to match your SQL Server instance:

python
Copy code
conn = pyodbc.connect(
    "Driver={SQL Server};"
    "Server=YOUR_SERVER_NAME;"
    "Database=Hotel_Inventory;"
    "Trusted_Connection=yes;"
)
Replace YOUR_SERVER_NAME using the name shown in SSMS login window, e.g.:

arduino
Copy code
Server Name Example:
DESKTOP-XYZ\SQLEXPRESS
⚠ Note: In Python strings, use double backslashes:

python
Copy code
"Server=DESKTOP-XYZ\\SQLEXPRESS;"
Save the file after editing.

5️⃣ Run the Application
Open terminal inside the project directory:

bash
Copy code
cd <project-folder-path>

python login_ui.py
Login as admin (default sample) to open the main dashboard.

✨ Features & Functionality
Feature	Description
Raw Material Management	Add materials, track stock, view perishable items
Menu & Ingredients	Add dishes with price & prep time, assign ingredients
Order Handling	View upcoming orders, sorted by prep time
Process Order	Processes one customer at a time, deletes from queue
Billing	Auto-generate PDF bills and store in /Bills folder
Completed Orders Report	All processed orders stored in completed_orders.csv
Dashboard	Total revenue, total orders, top-selling dish, low-stock alerts, graph of daily orders

🧾 Project Flow
Admin logs in

Menu + raw materials updated

Orders added to system

Orders processed one by one

PDF bill generated

Dashboard shows analytics

📂 Folder Structure
pgsql
Copy code
HotelManagementSystem/
│── Hotel_ui.py
│── login_ui.py
│── database.py
│── hotelManagementSys.sql
│── completed_orders.csv
│── Bills/
│── README.md
📍 Author
Tanmay Sharma
Python Developer 
📍 India
