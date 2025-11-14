from database import connect_db
import csv
from datetime import datetime
import pandas as pd

conn = connect_db()
cursor = conn.cursor()

while True:
    Start = int(input("\nWelcome to Hotel inventory System Choose what you want to do:\n"
                      "1.Show Menu and Supplies\n"
                      "2.Process Orders\n"
                      "3.Restock Supplies\n"
                      "4.Discard Daily Perishables\n"
                      "5.Add new Materials\n"
                      "6.Add new Menu Items\n"
                      "7.Total earnings and completed order\n"
                      "8.Exit\n"))


    if Start == 1:
        print("Supplies:")
        cursor.execute("SELECT * FROM Raw_Materials")
        raw_mtrl = cursor.fetchall()
        c = 1
        for mtrl in raw_mtrl:
            print(c, mtrl)
            c += 1

        print("\nMenu:\n")
        cursor.execute("Select * From Menu")
        Menu = cursor.fetchall()
        a = 1
        for itm in Menu:
            print(a, itm)
            a += 1

    elif Start == 2:
        cursor.execute("""
        SELECT TOP 5 O.O_id, O.Customer_name, M.Item_name, M.Price, M.Prep_Time
        FROM Orders O
        JOIN Menu M ON O.Food_id = M.Food_id
        ORDER BY M.Prep_Time ASC, M.Price DESC;
        """)

        queue = cursor.fetchall()

        if not queue:
            print("⚠️ No pending orders.")
        else:
            print("\n📋 Upcoming Orders Queue (by prep time):\n")
            print(f"{'Order ID':<10}{'Customer':<15}{'Item':<25}{'Prep Time (min)':<15}{'Price (₹)':<10}")
            print("-" * 75)

            for q in queue:
                print(f"{q[0]:<10}{q[1]:<15}{q[2]:<25}{q[4]:<15}{q[3]:<10}")
        cursor.execute("""
        SELECT TOP 1 O.O_id, O.Customer_name, O.Food_id, M.Item_name, M.Price, M.Prep_Time
        FROM Orders O
        JOIN Menu M ON O.Food_id = M.Food_id
        ORDER BY M.Prep_Time ASC, M.Price DESC;
        """)
        order = cursor.fetchone()

        if not order:
            print("⚠️ No orders found.")
            continue

        order_id = order[0]
        customer_name = order[1]
        food_id = order[2]
        food_name = order[3]
        price = order[4]
        prep_time = order[5]

        print(f"\n🍽️ Processing Order #{order_id} for {customer_name}")
        print(f"   Item: {food_name} | Price: ₹{price} | Prep Time: {prep_time} min\n")
        print(f"Processing Order ID: {order_id} for {customer_name}")

        cursor.execute(f"SELECT Material_id, Material_usage FROM Menu_Ingredients WHERE Food_id = {order_id}")
        items = cursor.fetchall()
        for itms in items:
            m_id = itms[0]
            needed = itms[1]
            cursor.execute(f"Select * from Raw_Materials where Material_id = {m_id}")
            raw_mtrl = cursor.fetchone()
            available = raw_mtrl[2]
            print(raw_mtrl)
            print(available)

            if needed <= available:
                new_qty = available - needed
                cursor.execute(f"UPDATE Raw_Materials SET Quantity = {new_qty} WHERE Material_id = {m_id}")
                print(f"Updated Material ID {m_id}: {available} → {new_qty}")
            else:
                print(f"⚠️ Not enough stock for Material ID {m_id}. Needed: {needed}, Available: {available}")
        conn.commit()

        cursor.execute("""
               SELECT O.O_id, O.Customer_name, M.Item_name, M.Price, O.Order_time
               FROM Orders O
               JOIN Menu M ON O.Food_id = M.Food_id
               WHERE O.O_id = ?
           """, (order_id,))
        order_data = cursor.fetchone()

        filename = "completed_orders.csv"
        with open(filename, "a", newline="") as file:
            writer = csv.writer(file)
            if file.tell() == 0:
                writer.writerow(["Order_ID", "Customer_Name", "Food_Name", "Price", "Order_Time", "Status"])
            writer.writerow([
                order_data[0], order_data[1], order_data[2], order_data[3],
                order_data[4].strftime("%Y-%m-%d %H:%M:%S"), "Completed"
            ])
        print(f"✅ Order {order_data[0]} exported to {filename}")

        # 🧹 Delete order
        cursor.execute("DELETE FROM Orders WHERE O_id = ?", (order_id,))
        conn.commit()
        print(f"🧹 Order {order_id} removed from Orders table.")

    elif Start == 3:
        addrwm = int(input("Enter what you want to restock(Material id): "))
        qtt = int(input("Enter Quantity: "))
        cursor.execute(f"UPDATE Raw_Materials SET Quantity = Quantity + {qtt} WHERE Material_id = {addrwm}")
        conn.commit()

        cursor.execute(f"SELECT * FROM Raw_Materials WHERE Material_id ={addrwm}")
        print(cursor.fetchall())

    elif Start == 4:
        cursor.execute("UPDATE Raw_Materials SET Quantity = 0 WHERE Is_Perishable = 1")
        conn.commit()
        print("✅ All perishable items reset for the day.")

    elif Start == 5:
        print("\n🧂 Add New Raw Material")
        new_material = input("Enter Material Name: ").strip()
        new_qty = float(input("Enter Quantity (in kg or pcs): "))
        perishable = input("Is it perishable? (yes/no): ").lower().startswith("y")

        cursor.execute("""
            INSERT INTO Raw_Materials (Material, Quantity, Is_Perishable)
            VALUES (?, ?, ?)
        """, (new_material, new_qty, 1 if perishable else 0))
        conn.commit()

        print(f"✅ New material '{new_material}' added successfully with quantity {new_qty}.")

    elif Start == 7:
        print("\n🍛 Add New Menu Item")
        new_item = input("Enter Item Name: ").strip()
        price = float(input("Enter Price (₹): "))
        prep_time = int(input("Enter Preparation Time (in minutes): "))

        # Insert into Menu table
        cursor.execute("""
            INSERT INTO Menu (Item_name, Price, Prep_Time)
            VALUES (?, ?, ?)
        """, (new_item, price, prep_time))
        conn.commit()

        # Fetch the Food_id of the new item
        cursor.execute("SELECT TOP 1 Food_id FROM Menu ORDER BY Food_id DESC")
        food_id = cursor.fetchone()[0]

        print("\n✅ Menu item added successfully!")
        print(f"Now, let's add ingredients for '{new_item}'.")

        # Show available raw materials
        cursor.execute("SELECT Material_id, Material FROM Raw_Materials")
        materials = cursor.fetchall()

        for mid, name in materials:
            print(f"{mid}. {name}")

        while True:
            add_ing = input("\nDo you want to add an ingredient? (yes/no): ").lower()
            if add_ing != "yes":
                break

            try:
                material_id = int(input("Enter Material ID: "))
                usage = float(input("Enter Quantity Used per Dish: "))
                cursor.execute("""
                    INSERT INTO Menu_Ingredients (Food_id, Material_id, Material_usage)
                    VALUES (?, ?, ?)
                """, (food_id, material_id, usage))
                conn.commit()
                print("✅ Ingredient added successfully!")
            except Exception as e:
                print("⚠️ Error adding ingredient:", e)

        print(f"\n🍽 New dish '{new_item}' added successfully with ingredients.")

    elif Start == 7:
        df = pd.read_csv("completed_orders.csv")
        print(df)
        print("Total Earnings Today: ₹", df["Price"].sum())

    elif Start == 8:
        print("Thank You")
        break



    else:
        print("Please enter valid number")