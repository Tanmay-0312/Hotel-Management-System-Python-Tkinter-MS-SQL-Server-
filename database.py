import pyodbc

def connect_db():
    conn = pyodbc.connect(
        "Driver={SQL Server};"
        r"Server=DESKTOP-DU41I82\SQLEXPRESS;"  # Example: DESKTOP-AB123\SQLEXPRESS
        "Database=Hotel_Inventory;"
        "Trusted_Connection=yes;"
    )
    return conn