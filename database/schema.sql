-- Hotel Management System Schema
-- Run: mysql -u root -p hotel < database/schema.sql

CREATE TABLE IF NOT EXISTS room (
    Roomno VARCHAR(30) PRIMARY KEY,
    Rtype VARCHAR(30) NOT NULL,
    Options VARCHAR(50) NOT NULL,
    Status VARCHAR(30) NOT NULL DEFAULT 'Vacant',
    Price INT NOT NULL,
    INDEX idx_room_type (Rtype, Options, Status)
);

CREATE TABLE IF NOT EXISTS food (
    code VARCHAR(30) PRIMARY KEY,
    Type VARCHAR(80),
    Dish VARCHAR(80) NOT NULL,
    Item VARCHAR(120) NOT NULL,
    Price DECIMAL(10, 2) NOT NULL,
    INDEX idx_food_dish (Dish, Type)
);

CREATE TABLE IF NOT EXISTS guest (
    code INT PRIMARY KEY,
    Name VARCHAR(80) NOT NULL,
    Regdate DATE NOT NULL,
    Room VARCHAR(30) NOT NULL,
    checkin DATE NOT NULL,
    checkout DATE NOT NULL,
    Status VARCHAR(30) NOT NULL DEFAULT 'Not Checked In',
    Days INT NOT NULL,
    Total INT NOT NULL,
    Charge DECIMAL(10, 2),
    ClosedAt DATETIME,
    FOREIGN KEY (Room) REFERENCES room(Roomno),
    INDEX idx_guest_status (Status),
    INDEX idx_guest_room (Room)
);

CREATE TABLE IF NOT EXISTS food_order (
    id INT AUTO_INCREMENT PRIMARY KEY,
    guest_code INT NOT NULL,
    Item VARCHAR(120) NOT NULL,
    Quantity INT NOT NULL,
    Price DECIMAL(10, 2) NOT NULL,
    OrderedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (guest_code) REFERENCES guest(code)
);

-- Seed rooms (idempotent via INSERT IGNORE)
INSERT IGNORE INTO room VALUES
('D201', 'Double Room', 'Single Bath', 'Vacant', 80),
('D202', 'Double Room', 'Single Bath', 'Vacant', 80),
('D203', 'Double Room', 'Single Bath', 'Vacant', 80),
('D204', 'Double Room', 'Single Bath', 'Vacant', 80),
('D205', 'Double Room', 'Double Bath', 'Vacant', 90),
('D206', 'Double Room', 'Double Bath', 'Vacant', 90),
('D207', 'Double Room', 'Double Bath', 'Vacant', 90),
('PH401', 'Penthouse', 'Double Room + 1 kids Room', 'Vacant', 200),
('PH402', 'Penthouse', 'Triple Room + 2 kids Room', 'Vacant', 250),
('S101', 'Single Room', 'Single Bed', 'Vacant', 30),
('S102', 'Single Room', 'Single Bed', 'Vacant', 30),
('S103', 'Single Room', 'Single Bed', 'Vacant', 30),
('S104', 'Single Room', 'Single Bed', 'Vacant', 30),
('S105', 'Single Room', 'Double Bed', 'Vacant', 50),
('S106', 'Single Room', 'Double Bed', 'Vacant', 50),
('S107', 'Single Room', 'Double Bed', 'Vacant', 50),
('S108', 'Single Room', 'Double Bed', 'Vacant', 50),
('ST301', 'Suite Room', 'Single Room- Single Bath', 'Vacant', 120),
('ST302', 'Suite Room', 'Single Room- Single Bath', 'Vacant', 120),
('ST303', 'Suite Room', 'Double Room- Double Bath', 'Vacant', 140),
('ST304', 'Suite Room', 'Double Room- Double Bath', 'Vacant', 140),
('ST305', 'Suite Room', 'Triple Room- Triple Bath', 'Vacant', 160);

-- Seed food menu
INSERT IGNORE INTO food VALUES
('IDB1', 'Breakfast', 'Indian Dish', 'Masala Dosa Sambar/Chutney', 1.00),
('IDB2', 'Breakfast', 'Indian Dish', 'Idly Sambar/ Chutney', 1.00),
('IDB3', 'Breakfast', 'Indian Dish', 'Palak Paratha (2ps)', 1.20),
('IDB4', 'Breakfast', 'Indian Dish', 'Aloo Paratha (2ps)', 1.20),
('IDB5', 'Breakfast', 'Indian Dish', 'Paav Bhaji', 0.70),
('IDB6', 'Breakfast', 'Indian Dish', 'Poori Bhaji (4ps)', 1.30),
('IDB7', 'Breakfast', 'Indian Dish', 'Poori Chana (4ps)', 1.30),
('IDB8', 'Breakfast', 'Indian Dish', 'Grand Tiffin', 1.50),
('IDL1', 'Lunch', 'Indian Dish', 'Veg Biriyani', 1.20),
('IDL2', 'Lunch', 'Indian Dish', 'Chicken Biriyani', 1.40),
('IDL3', 'Lunch', 'Indian Dish', 'Fried Rice w/ Butter Chicken', 1.50),
('IDL4', 'Lunch', 'Indian Dish', 'Fried Rice w/ Gobi Manchurian', 1.50),
('IDL5', 'Lunch', 'Indian Dish', 'Lemon Rice w/ curd', 1.00),
('IDL6', 'Lunch', 'Indian Dish', 'White Rice w/ chicken', 0.80),
('IDL7', 'Lunch', 'Indian Dish', 'White Rice w/ fish', 0.90),
('IDD1', 'Dinner', 'Indian Dish', 'Roti (4ps) w/ Paneer tikka', 1.00),
('IDD2', 'Dinner', 'Indian Dish', 'Roti (4ps) w/ Palak Paneer', 1.20),
('IDD3', 'Dinner', 'Indian Dish', 'Roti (4ps) w/ Butter Chicken', 1.20),
('IDD4', 'Dinner', 'Indian Dish', 'Roti (4ps) w/ dal', 1.00),
('IDD5', 'Dinner', 'Indian Dish', 'Roti (4ps) w/ Gobi Manchurian', 1.30),
('IDD6', 'Dinner', 'Indian Dish', 'Aloo Paratha (2ps)', 1.20),
('CD1', NULL, 'Chinese Dish', 'Chinese Noodles', 1.20),
('CD2', NULL, 'Chinese Dish', 'Kung Pao Chicken', 1.00),
('CD3', NULL, 'Chinese Dish', 'Pekin Duck', 1.50),
('CD4', NULL, 'Chinese Dish', 'Scallion pancakes', 1.20),
('S1', NULL, 'Soup', 'Hot and Sour soup', 0.80),
('S2', NULL, 'Soup', 'Chicken Soup', 1.00),
('S3', NULL, 'Soup', 'Mushroom Soup', 1.00),
('HB1', NULL, 'Hot Beverage', 'Milk Tea', 0.20),
('HB2', NULL, 'Hot Beverage', 'Ginger Tea', 0.40),
('HB3', NULL, 'Hot Beverage', 'Iced Tea', 0.50),
('HB4', NULL, 'Hot Beverage', 'Milk Coffee', 0.50),
('HB5', NULL, 'Hot Beverage', 'Black Coffee', 0.40),
('HB6', NULL, 'Hot Beverage', 'Cappuccino', 0.80),
('HB7', NULL, 'Hot Beverage', 'Iced Coffee', 0.50),
('HB8', NULL, 'Hot Beverage', 'Hot Chocolate', 0.80),
('J1', NULL, 'Juice', 'Apple (medium)', 0.80),
('J2', NULL, 'Juice', 'Mango (medium)', 0.80),
('J3', NULL, 'Juice', 'Orange (medium)', 0.80),
('J4', NULL, 'Juice', 'Cocktail (medium)', 1.00);
