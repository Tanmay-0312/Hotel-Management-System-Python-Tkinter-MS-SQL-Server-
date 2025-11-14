
CREATE DATABASE Hotel_Inventory;


USE Hotel_Inventory;

CREATE TABLE Raw_Materials (
    Material_id INT IDENTITY(1,1) PRIMARY KEY,
    Material VARCHAR(50) NOT NULL,
    Quantity DECIMAL(10,2) NOT NULL  -- stock in units (kg, pcs, etc.)
);

CREATE TABLE Menu (
    Food_id INT IDENTITY(1,1) PRIMARY KEY,
    Item_name VARCHAR(100) NOT NULL,
    Price DECIMAL(10,2) NOT NULL
);

CREATE TABLE Menu_Ingredients (
    Mi_id INT IDENTITY(1,1) PRIMARY KEY,
    Food_id INT NOT NULL,
    Material_id INT NOT NULL,
    Material_usage DECIMAL(10,2) NOT NULL, -- qty needed per order
    FOREIGN KEY (Food_id) REFERENCES Menu(Food_id),
    FOREIGN KEY (Material_id) REFERENCES Raw_Materials(Material_id)
);


CREATE TABLE Orders (
    O_id INT IDENTITY(1,1) PRIMARY KEY,
    Customer_name VARCHAR(100) NOT NULL,
    Food_id INT NOT NULL,
    Order_time DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (Food_id) REFERENCES Menu(Food_id)
);

INSERT INTO Raw_Materials (Material, Quantity)
VALUES
('Tomato', 500.00),
('Cheese', 300.00),
('Bread', 200.00),
('Potato', 1000.00),
('Pasta', 600.00),
('Butter', 250.00),
('Paneer', 150.00),
('Onion', 400.00);

INSERT INTO Menu (Item_name, Price)
VALUES
('Cheese Sandwich', 120.00),
('Tomato Soup', 80.00),
('French Fries', 100.00),
('Paneer Tikka', 200.00);

INSERT INTO Menu_Ingredients (Food_id, Material_id, Material_usage)
VALUES
-- Cheese Sandwich (Food_id = 1)
(1, 3, 2.00),  -- Bread 2 slices
(1, 2, 1.50),  -- Cheese 1.5 units
(1, 6, 0.50),  -- Butter 0.5 units

-- Tomato Soup (Food_id = 2)
(2, 1, 3.00),  -- Tomato 3 units
(2, 8, 1.00),  -- Onion 1 unit

-- French Fries (Food_id = 3)
(3, 4, 4.00),  -- Potato 4 units
(3, 6, 0.20),  -- Butter 0.2 units

-- Paneer Tikka (Food_id = 4)
(4, 7, 2.50),  -- Paneer 2.5 units
(4, 8, 1.00);  -- Onion 1 unit

select * from Menu_Ingredients;

select * from Menu

INSERT INTO Orders (Customer_name, Food_id)
VALUES 
('Rohan', 1),   -- Cheese Sandwich
('Priya', 2),   -- Tomato Soup
('Amit', 3),    -- French Fries
('Sneha', 4);   -- Paneer Tikka

SELECT TOP 1 * FROM Orders ORDER BY O_id DESC
SELECT * FROM Orders

select * from Raw_Materials
DELETE FROM Orders WHERE O_id = 4;

ALTER TABLE Menu ADD Prep_Time INT;

UPDATE Menu SET Prep_Time = 5 WHERE Item_name = 'Tomato Soup';
UPDATE Menu SET Prep_Time = 7 WHERE Item_name = 'Cheese Sandwich';
UPDATE Menu SET Prep_Time = 8 WHERE Item_name = 'French Fries';
UPDATE Menu SET Prep_Time = 10 WHERE Item_name = 'White Sauce Pasta';
UPDATE Menu SET Prep_Time = 12 WHERE Item_name = 'Paneer Tikka';
UPDATE Menu SET Prep_Time = 6 WHERE Item_name = 'Garlic Bread';

select * from Menu

CREATE TABLE Daily_Use_Stock (
    Daily_id INT IDENTITY(1,1) PRIMARY KEY,
    Item_Name VARCHAR(100) NOT NULL,
    Quantity DECIMAL(10,2) NOT NULL,
    Threshold DECIMAL(10,2) NOT NULL  -- For low stock warning
);

INSERT INTO Daily_Use_Stock (Item_Name, Quantity, Threshold)
VALUES
('Milk', 20, 5),
('Paneer', 10, 3),
('Eggs', 30, 10),
('Curd', 15, 5),
('Bread', 25, 8);

ALTER TABLE Raw_Materials
ADD Is_Perishable BIT DEFAULT 0;

UPDATE Raw_Materials
SET Is_Perishable = 1
WHERE Material IN ('Milk', 'Paneer', 'Curd', 'Eggs', 'Bread');

select * from Raw_Materials
drop table orders


CREATE TABLE Customers (
    Customer_ID INT IDENTITY(1,1) PRIMARY KEY,
    Full_Name VARCHAR(100) NOT NULL,
    Username VARCHAR(50) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    Email VARCHAR(100),
    Created_At DATETIME DEFAULT GETDATE()
);

select * from Customer_Accounts
drop table Orders

CREATE TABLE Users (
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(20) CHECK (role IN ('Admin', 'Customer')) NOT NULL
);


select * from Users
drop table Users