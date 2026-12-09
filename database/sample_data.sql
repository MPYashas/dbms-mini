-- =============================================================
-- Smart Parking Management System - Sample Data
-- =============================================================

USE smart_parking_db;

-- -----------------------------------------------------------
-- Users (passwords are bcrypt hashes of shown passwords)
-- admin123 / operator123
-- Hash values will be replaced at runtime by setup script,
-- but we insert placeholder hashes here for direct SQL import.
-- -----------------------------------------------------------
INSERT INTO Users (username, password_hash, full_name, role) VALUES
('admin',    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMeBPxRTEZwGxjYGpUxLgj5t9W', 'System Administrator', 'admin'),
('operator1','$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC2/CQOQL.h4E5TqS.Ky', 'Ravi Kumar',           'operator'),
('operator2','$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC2/CQOQL.h4E5TqS.Ky', 'Meena Sharma',         'operator');

-- -----------------------------------------------------------
-- Pricing Rules
-- -----------------------------------------------------------
INSERT INTO Pricing_Rules (vehicle_type, base_charge, hourly_rate, daily_max_charge) VALUES
('Two Wheeler',   10.00, 5.00,  80.00),
('Four Wheeler',  20.00, 10.00, 150.00),
('Heavy Vehicle', 50.00, 25.00, 400.00);

-- -----------------------------------------------------------
-- Owners (10 records)
-- -----------------------------------------------------------
INSERT INTO Owner (owner_name, phone_number, email, address) VALUES
('Arjun Reddy',    '9876543210', 'arjun.reddy@gmail.com',    'Flat 12, MG Road, Bengaluru'),
('Priya Nair',     '9876543211', 'priya.nair@gmail.com',     '23, Anna Salai, Chennai'),
('Suresh Patel',   '9876543212', 'suresh.patel@gmail.com',   '45, Gandhi Nagar, Ahmedabad'),
('Kavya Sharma',   '9876543213', 'kavya.sharma@gmail.com',   '7, Nehru Place, Delhi'),
('Rohit Joshi',    '9876543214', 'rohit.joshi@gmail.com',    '89, FC Road, Pune'),
('Anjali Singh',   '9876543215', 'anjali.singh@gmail.com',   '34, Park Street, Kolkata'),
('Vikram Menon',   '9876543216', 'vikram.menon@gmail.com',   '56, MG Road, Kochi'),
('Deepa Krishnan', '9876543217', 'deepa.krishnan@gmail.com', '12, Jubilee Hills, Hyderabad'),
('Manoj Tiwari',   '9876543218', 'manoj.tiwari@gmail.com',   '78, Civil Lines, Allahabad'),
('Sneha Kulkarni', '9876543219', 'sneha.kulkarni@gmail.com', '90, Laxmi Road, Pune');

-- -----------------------------------------------------------
-- Vehicles (15 records)
-- -----------------------------------------------------------
INSERT INTO Vehicle (owner_id, registration_number, vehicle_type, vehicle_model, vehicle_color) VALUES
(1,  'KA01AB1234', 'Four Wheeler', 'Honda City',      'White'),
(1,  'KA01CD5678', 'Two Wheeler',  'Honda Activa',    'Blue'),
(2,  'TN02EF9012', 'Four Wheeler', 'Maruti Swift',    'Red'),
(3,  'GJ03GH3456', 'Four Wheeler', 'Toyota Innova',   'Silver'),
(4,  'DL04IJ7890', 'Two Wheeler',  'Bajaj Pulsar',    'Black'),
(5,  'MH05KL1234', 'Four Wheeler', 'Hyundai Creta',   'Blue'),
(6,  'WB06MN5678', 'Two Wheeler',  'TVS Apache',      'Red'),
(7,  'KL07OP9012', 'Four Wheeler', 'Kia Seltos',      'Grey'),
(8,  'TS08QR3456', 'Two Wheeler',  'Royal Enfield',   'Black'),
(9,  'UP09ST7890', 'Heavy Vehicle','Tata Trucks 407', 'Yellow'),
(10, 'MH10UV1234', 'Four Wheeler', 'Mahindra XUV500', 'Brown'),
(2,  'TN02WX5678', 'Two Wheeler',  'Hero Splendor',   'Green'),
(5,  'MH05YZ9012', 'Two Wheeler',  'Suzuki Access',   'White'),
(7,  'KL07AB3456', 'Four Wheeler', 'Ford EcoSport',   'Orange'),
(3,  'GJ03CD7890', 'Heavy Vehicle','Ashok Leyland Bus','White');

-- -----------------------------------------------------------
-- Parking Lots (2 lots)
-- -----------------------------------------------------------
INSERT INTO Parking_Lot (lot_name, location, total_capacity, opening_time, closing_time, status) VALUES
('Central Parking Complex', 'MG Road, Bengaluru',       50, '06:00:00', '23:00:00', 'Active'),
('East Wing Parking',       'Whitefield, Bengaluru',    30, '00:00:00', '23:59:59', 'Active');

-- -----------------------------------------------------------
-- Parking Slots (25 slots for lot 1, 15 for lot 2)
-- -----------------------------------------------------------
-- Lot 1 (lot_id=1): Floor 1 - Two Wheeler (10), Four Wheeler (12), Heavy (3)
INSERT INTO Parking_Slot (lot_id, slot_number, slot_type, slot_status, floor_number) VALUES
(1, 'TW-01', 'Two Wheeler',   'Available', 1),
(1, 'TW-02', 'Two Wheeler',   'Available', 1),
(1, 'TW-03', 'Two Wheeler',   'Available', 1),
(1, 'TW-04', 'Two Wheeler',   'Available', 1),
(1, 'TW-05', 'Two Wheeler',   'Available', 1),
(1, 'TW-06', 'Two Wheeler',   'Occupied',  1),
(1, 'TW-07', 'Two Wheeler',   'Available', 1),
(1, 'TW-08', 'Two Wheeler',   'Maintenance',1),
(1, 'TW-09', 'Two Wheeler',   'Available', 1),
(1, 'TW-10', 'Two Wheeler',   'Available', 1),
(1, 'FW-01', 'Four Wheeler',  'Available', 1),
(1, 'FW-02', 'Four Wheeler',  'Available', 1),
(1, 'FW-03', 'Four Wheeler',  'Occupied',  1),
(1, 'FW-04', 'Four Wheeler',  'Available', 1),
(1, 'FW-05', 'Four Wheeler',  'Occupied',  1),
(1, 'FW-06', 'Four Wheeler',  'Available', 2),
(1, 'FW-07', 'Four Wheeler',  'Available', 2),
(1, 'FW-08', 'Four Wheeler',  'Occupied',  2),
(1, 'FW-09', 'Four Wheeler',  'Available', 2),
(1, 'FW-10', 'Four Wheeler',  'Available', 2),
(1, 'FW-11', 'Four Wheeler',  'Maintenance',2),
(1, 'FW-12', 'Four Wheeler',  'Available', 2),
(1, 'HV-01', 'Heavy Vehicle', 'Available', 1),
(1, 'HV-02', 'Heavy Vehicle', 'Occupied',  1),
(1, 'HV-03', 'Heavy Vehicle', 'Available', 1);

-- Lot 2 (lot_id=2)
INSERT INTO Parking_Slot (lot_id, slot_number, slot_type, slot_status, floor_number) VALUES
(2, 'TW-01', 'Two Wheeler',   'Available', 1),
(2, 'TW-02', 'Two Wheeler',   'Occupied',  1),
(2, 'TW-03', 'Two Wheeler',   'Available', 1),
(2, 'TW-04', 'Two Wheeler',   'Available', 1),
(2, 'TW-05', 'Two Wheeler',   'Available', 1),
(2, 'FW-01', 'Four Wheeler',  'Available', 1),
(2, 'FW-02', 'Four Wheeler',  'Available', 1),
(2, 'FW-03', 'Four Wheeler',  'Occupied',  1),
(2, 'FW-04', 'Four Wheeler',  'Available', 1),
(2, 'FW-05', 'Four Wheeler',  'Maintenance',1),
(2, 'FW-06', 'Four Wheeler',  'Available', 2),
(2, 'FW-07', 'Four Wheeler',  'Available', 2),
(2, 'FW-08', 'Four Wheeler',  'Available', 2),
(2, 'HV-01', 'Heavy Vehicle', 'Available', 1),
(2, 'HV-02', 'Heavy Vehicle', 'Occupied',  1);

-- -----------------------------------------------------------
-- Parking Records (15+ sessions; some active, some completed)
-- Active records reference slots currently marked 'Occupied'
-- -----------------------------------------------------------
-- Completed sessions (older dates)
INSERT INTO Parking_Record (vehicle_id, slot_id, entry_time, exit_time, parking_duration, total_amount, parking_status) VALUES
(1,  11, '2025-01-15 09:00:00', '2025-01-15 12:30:00', 3.5000,  55.00, 'Completed'),
(2,   1, '2025-01-15 10:00:00', '2025-01-15 11:30:00', 1.5000,  17.50, 'Completed'),
(3,  12, '2025-01-16 08:00:00', '2025-01-16 14:00:00', 6.0000,  80.00, 'Completed'),
(4,  23, '2025-01-16 07:00:00', '2025-01-16 20:00:00',13.0000, 375.00, 'Completed'),
(5,   4, '2025-01-17 09:30:00', '2025-01-17 10:30:00', 1.0000,  10.00, 'Completed'),
(6,  14, '2025-01-17 11:00:00', '2025-01-17 13:00:00', 2.0000,  40.00, 'Completed'),
(7,   5, '2025-01-18 08:00:00', '2025-01-18 09:00:00', 1.0000,  10.00, 'Completed'),
(8,  31, '2025-01-18 10:00:00', '2025-01-18 11:00:00', 1.0000,  10.00, 'Completed'),
(9,  38, '2025-01-19 06:00:00', '2025-01-19 18:00:00',12.0000, 375.00, 'Completed'),
(10, 20, '2025-01-19 09:00:00', '2025-01-19 17:00:00', 8.0000, 100.00, 'Completed'),
(11, 19, '2025-01-20 07:00:00', '2025-01-20 09:00:00', 2.0000,  40.00, 'Completed'),
(12,  7, '2025-01-20 10:00:00', '2025-01-20 12:00:00', 2.0000,  20.00, 'Completed'),
(13,  9, '2025-01-21 08:00:00', '2025-01-21 10:00:00', 2.0000,  20.00, 'Completed'),
(14, 32, '2025-01-21 11:00:00', '2025-01-21 15:00:00', 4.0000,  60.00, 'Completed'),
(15, 25, '2025-01-22 07:00:00', '2025-01-22 19:00:00',12.0000, 350.00, 'Completed');

-- Active sessions (slot_ids currently 'Occupied'): 6,13,15,18,24,27,33,40
INSERT INTO Parking_Record (vehicle_id, slot_id, entry_time, parking_status) VALUES
(1,   6, NOW() - INTERVAL 2 HOUR,  'Active'),  -- vehicle 1 Two Wheeler TW-06 lot1
(3,  13, NOW() - INTERVAL 1 HOUR,  'Active'),  -- vehicle 3 Four Wheeler FW-03 lot1
(5,  15, NOW() - INTERVAL 3 HOUR,  'Active'),  -- vehicle 5 Four Wheeler FW-05 lot1
(8,  18, NOW() - INTERVAL 30 MINUTE,'Active'), -- vehicle 8 Four Wheeler FW-08 lot1
(9,  24, NOW() - INTERVAL 5 HOUR,  'Active'),  -- vehicle 9 Heavy HV-02 lot1
(12, 27, NOW() - INTERVAL 1 HOUR,  'Active'),  -- vehicle 12 Two Wheeler TW-02 lot2
(7,  33, NOW() - INTERVAL 2 HOUR,  'Active'),  -- vehicle 7 Four Wheeler FW-03 lot2
(15, 40, NOW() - INTERVAL 4 HOUR,  'Active');  -- vehicle 15 Heavy HV-02 lot2

-- -----------------------------------------------------------
-- Payments (for completed sessions)
-- -----------------------------------------------------------
INSERT INTO Payment (parking_id, payment_date, amount, payment_method, payment_status, transaction_reference) VALUES
(1,  '2025-01-15 12:35:00', 55.00,  'Cash', 'Completed', NULL),
(2,  '2025-01-15 11:35:00', 17.50,  'UPI',  'Completed', 'UPI2501151135'),
(3,  '2025-01-16 14:05:00', 80.00,  'Card', 'Completed', 'CARD250116001'),
(4,  '2025-01-16 20:05:00', 375.00, 'Cash', 'Completed', NULL),
(5,  '2025-01-17 10:35:00', 10.00,  'Cash', 'Completed', NULL),
(6,  '2025-01-17 13:05:00', 40.00,  'UPI',  'Completed', 'UPI2501171305'),
(7,  '2025-01-18 09:05:00', 10.00,  'Cash', 'Completed', NULL),
(8,  '2025-01-18 11:05:00', 10.00,  'Cash', 'Completed', NULL),
(9,  '2025-01-19 18:05:00', 375.00, 'Card', 'Completed', 'CARD250119001'),
(10, '2025-01-19 17:05:00', 100.00, 'UPI',  'Completed', 'UPI2501191705'),
(11, '2025-01-20 09:05:00', 40.00,  'Cash', 'Completed', NULL),
(12, '2025-01-20 12:05:00', 20.00,  'UPI',  'Completed', 'UPI2501201205'),
(13, '2025-01-21 10:05:00', 20.00,  'Cash', 'Completed', NULL),
(14, '2025-01-21 15:05:00', 60.00,  'Card', 'Completed', 'CARD250121001'),
(15, '2025-01-22 19:05:00', 350.00, 'Cash', 'Completed', NULL);
