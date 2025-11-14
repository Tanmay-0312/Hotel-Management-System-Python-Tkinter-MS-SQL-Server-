from database import connect_db

conn = connect_db()
cursor = conn.cursor()


while True:
    cStart = int(input("\nWelcome to Customer view. Enter what you want to do\n"
                       "1.View Menu"
                       "2.Place Order"
                       "3.Exit"))

    if cStart == 1:
        cursor.execute("SELECT * FROM MENU")
        print(cursor.fetchall())

    elif cStart == 2:
        cust_name = input("Enter your name: ")
        print("\n--- MENU ---")
        cursor.execute("SELECT Food_id, Item_name, Price FROM Menu")
        for f_id, name, price in cursor.fetchall():
            print(f"{name} - ₹{price}")

        food_name = input("\nEnter the name of the food you want to order: ").strip()

        # Find the Food_id for the given name
        cursor.execute("SELECT Food_id FROM Menu WHERE LOWER(Item_name) = LOWER(?)", (food_name,))
        result = cursor.fetchone()

        if result:
            food_id = result[0]
            cursor.execute(
                "INSERT INTO Orders (Customer_name, Food_id) VALUES (?, ?)",
                (cust_name, food_id)
            )
            conn.commit()
            print(f"✅ Order placed successfully for {cust_name} ({food_name})!")
        else:
            print(f"⚠️ '{food_name}' not found in the menu. Please check spelling.")

    elif cStart == 3:
        print("Thank you")
        break