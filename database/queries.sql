-- =============================================================
-- Smart Parking Management System
-- Academic SQL Queries for DBMS Evaluation (CO3)
-- At least 15 queries + VIEW + TRIGGER demonstrations
-- =============================================================

USE smart_parking_db;

-- -----------------------------------------------------------
-- QUERY 1: SELECT - Display all registered vehicles with owner
-- -----------------------------------------------------------
-- Purpose: Retrieve complete vehicle registry.
SELECT
    v.vehicle_id,
    v.registration_number,
    v.vehicle_type,
    v.vehicle_model,
    v.vehicle_color,
    o.owner_name,
    o.phone_number,
    v.created_at
FROM Vehicle v
JOIN Owner o ON v.owner_id = o.owner_id
ORDER BY v.created_at DESC;

-- -----------------------------------------------------------
-- QUERY 2: INSERT - Add a new owner
-- -----------------------------------------------------------
-- Purpose: Demonstrate INSERT with NOT NULL and UNIQUE constraints.
INSERT INTO Owner (owner_name, phone_number, email, address)
VALUES ('Test User', '9000000001', 'testuser@example.com', '1, Test Street, Bengaluru');

-- -----------------------------------------------------------
-- QUERY 3: UPDATE - Modify vehicle information
-- -----------------------------------------------------------
-- Purpose: Demonstrate UPDATE with WHERE clause.
UPDATE Vehicle
SET vehicle_color = 'Pearl White',
    vehicle_model = 'Honda City ZX'
WHERE registration_number = 'KA01AB1234';

-- -----------------------------------------------------------
-- QUERY 4: DELETE - Remove a safe record (no FK dependencies)
-- -----------------------------------------------------------
-- Purpose: Demonstrate DELETE; the inserted test owner has no vehicles.
DELETE FROM Owner
WHERE phone_number = '9000000001';

-- -----------------------------------------------------------
-- QUERY 5: INNER JOIN - Owner and Vehicle
-- -----------------------------------------------------------
-- Purpose: Retrieve each owner's registered vehicles.
SELECT
    o.owner_id,
    o.owner_name,
    o.phone_number,
    v.registration_number,
    v.vehicle_type,
    v.vehicle_model
FROM Owner o
INNER JOIN Vehicle v ON o.owner_id = v.owner_id
ORDER BY o.owner_name;

-- -----------------------------------------------------------
-- QUERY 6: Multi-table JOIN - Vehicle, Parking_Record, Parking_Slot
-- -----------------------------------------------------------
-- Purpose: Get the complete parking session history with slot info.
SELECT
    pr.parking_id,
    v.registration_number,
    o.owner_name,
    ps.slot_number,
    pl.lot_name,
    pr.entry_time,
    pr.exit_time,
    pr.parking_duration,
    pr.total_amount,
    pr.parking_status
FROM Parking_Record pr
JOIN Vehicle      v  ON pr.vehicle_id = v.vehicle_id
JOIN Owner        o  ON v.owner_id    = o.owner_id
JOIN Parking_Slot ps ON pr.slot_id    = ps.slot_id
JOIN Parking_Lot  pl ON ps.lot_id     = pl.lot_id
ORDER BY pr.entry_time DESC;

-- -----------------------------------------------------------
-- QUERY 7: LEFT JOIN - Vehicles that have NEVER parked
-- -----------------------------------------------------------
-- Purpose: Identify vehicles never used parking (LEFT JOIN + IS NULL).
SELECT
    v.vehicle_id,
    v.registration_number,
    v.vehicle_type,
    o.owner_name,
    o.phone_number
FROM Vehicle v
LEFT JOIN Parking_Record pr ON v.vehicle_id = pr.vehicle_id
LEFT JOIN Owner o ON v.owner_id = o.owner_id
WHERE pr.parking_id IS NULL;

-- -----------------------------------------------------------
-- QUERY 8: Subquery - Vehicles with above-average parking expenditure
-- -----------------------------------------------------------
-- Purpose: Demonstrate correlated subquery with aggregation.
SELECT
    v.registration_number,
    o.owner_name,
    SUM(pr.total_amount) AS total_spent
FROM Vehicle v
JOIN Owner          o  ON v.owner_id    = o.owner_id
JOIN Parking_Record pr ON v.vehicle_id  = pr.vehicle_id
WHERE pr.parking_status = 'Completed'
GROUP BY v.vehicle_id, v.registration_number, o.owner_name
HAVING SUM(pr.total_amount) > (
    SELECT AVG(session_total)
    FROM (
        SELECT vehicle_id, SUM(total_amount) AS session_total
        FROM Parking_Record
        WHERE parking_status = 'Completed'
        GROUP BY vehicle_id
    ) AS vehicle_totals
)
ORDER BY total_spent DESC;

-- -----------------------------------------------------------
-- QUERY 9: Aggregate - Total daily revenue
-- -----------------------------------------------------------
-- Purpose: Demonstrate DATE(), SUM(), GROUP BY on date.
SELECT
    DATE(pay.payment_date)  AS revenue_date,
    COUNT(pay.payment_id)   AS total_transactions,
    SUM(pay.amount)         AS total_revenue
FROM Payment pay
WHERE pay.payment_status = 'Completed'
GROUP BY DATE(pay.payment_date)
ORDER BY revenue_date DESC;

-- -----------------------------------------------------------
-- QUERY 10: GROUP BY - Parking sessions per vehicle type
-- -----------------------------------------------------------
-- Purpose: Analyze parking usage by vehicle category.
SELECT
    v.vehicle_type,
    COUNT(pr.parking_id)        AS total_sessions,
    SUM(pr.total_amount)        AS total_revenue,
    AVG(pr.parking_duration)    AS avg_duration_hours
FROM Vehicle v
JOIN Parking_Record pr ON v.vehicle_id = pr.vehicle_id
WHERE pr.parking_status = 'Completed'
GROUP BY v.vehicle_type
ORDER BY total_sessions DESC;

-- -----------------------------------------------------------
-- QUERY 11: HAVING - Parking lots with occupancy above 50%
-- -----------------------------------------------------------
-- Purpose: Identify over-utilized lots using HAVING on aggregate.
SELECT
    pl.lot_id,
    pl.lot_name,
    pl.total_capacity,
    COUNT(ps.slot_id)                                        AS total_slots,
    SUM(CASE WHEN ps.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
    ROUND(
        SUM(CASE WHEN ps.slot_status = 'Occupied' THEN 1 ELSE 0 END)
        / COUNT(ps.slot_id) * 100, 2
    )                                                        AS occupancy_percent
FROM Parking_Lot  pl
JOIN Parking_Slot ps ON pl.lot_id = ps.lot_id
GROUP BY pl.lot_id, pl.lot_name, pl.total_capacity
HAVING occupancy_percent > 20
ORDER BY occupancy_percent DESC;

-- -----------------------------------------------------------
-- QUERY 12: Available parking slots
-- -----------------------------------------------------------
-- Purpose: Retrieve all currently available slots with lot info.
SELECT
    pl.lot_name,
    pl.location,
    ps.slot_number,
    ps.slot_type,
    ps.floor_number,
    ps.slot_status
FROM Parking_Slot ps
JOIN Parking_Lot  pl ON ps.lot_id = pl.lot_id
WHERE ps.slot_status = 'Available'
ORDER BY pl.lot_name, ps.slot_type, ps.slot_number;

-- -----------------------------------------------------------
-- QUERY 13: Most frequently used parking slots
-- -----------------------------------------------------------
-- Purpose: Identify high-demand slots for infrastructure planning.
SELECT
    ps.slot_number,
    pl.lot_name,
    ps.slot_type,
    COUNT(pr.parking_id) AS times_used
FROM Parking_Slot  ps
JOIN Parking_Lot   pl ON ps.lot_id    = pl.lot_id
LEFT JOIN Parking_Record pr ON ps.slot_id = pr.slot_id
GROUP BY ps.slot_id, ps.slot_number, pl.lot_name, ps.slot_type
ORDER BY times_used DESC
LIMIT 10;

-- -----------------------------------------------------------
-- QUERY 14: Peak parking hours
-- -----------------------------------------------------------
-- Purpose: Identify hours with maximum vehicle entries.
SELECT
    HOUR(pr.entry_time)        AS entry_hour,
    COUNT(pr.parking_id)       AS vehicle_count,
    CONCAT(HOUR(pr.entry_time), ':00 - ', HOUR(pr.entry_time)+1, ':00') AS time_slot
FROM Parking_Record pr
GROUP BY HOUR(pr.entry_time)
ORDER BY vehicle_count DESC;

-- -----------------------------------------------------------
-- QUERY 15: Parking lot generating highest revenue
-- -----------------------------------------------------------
-- Purpose: Revenue comparison across lots.
SELECT
    pl.lot_id,
    pl.lot_name,
    pl.location,
    COUNT(pr.parking_id)  AS total_sessions,
    SUM(pr.total_amount)  AS total_revenue,
    AVG(pr.total_amount)  AS avg_per_session
FROM Parking_Lot    pl
JOIN Parking_Slot   ps ON pl.lot_id    = ps.lot_id
JOIN Parking_Record pr ON ps.slot_id   = pr.slot_id
WHERE pr.parking_status = 'Completed'
GROUP BY pl.lot_id, pl.lot_name, pl.location
ORDER BY total_revenue DESC;

-- -----------------------------------------------------------
-- QUERY 16: Average parking duration per vehicle type
-- -----------------------------------------------------------
SELECT
    v.vehicle_type,
    ROUND(AVG(pr.parking_duration), 2) AS avg_duration_hours,
    MIN(pr.parking_duration)           AS min_duration,
    MAX(pr.parking_duration)           AS max_duration
FROM Parking_Record pr
JOIN Vehicle v ON pr.vehicle_id = v.vehicle_id
WHERE pr.parking_status = 'Completed'
  AND pr.parking_duration IS NOT NULL
GROUP BY v.vehicle_type;

-- -----------------------------------------------------------
-- QUERY 17: Owners with multiple vehicles
-- -----------------------------------------------------------
SELECT
    o.owner_id,
    o.owner_name,
    o.phone_number,
    COUNT(v.vehicle_id) AS vehicle_count,
    GROUP_CONCAT(v.registration_number SEPARATOR ', ') AS vehicles
FROM Owner o
JOIN Vehicle v ON o.owner_id = v.owner_id
GROUP BY o.owner_id, o.owner_name, o.phone_number
HAVING vehicle_count > 1
ORDER BY vehicle_count DESC;

-- -----------------------------------------------------------
-- QUERY 18: Vehicles with multiple parking sessions
-- -----------------------------------------------------------
SELECT
    v.registration_number,
    o.owner_name,
    v.vehicle_type,
    COUNT(pr.parking_id)   AS total_sessions,
    SUM(pr.total_amount)   AS total_amount_paid
FROM Vehicle v
JOIN Owner          o  ON v.owner_id   = o.owner_id
JOIN Parking_Record pr ON v.vehicle_id = pr.vehicle_id
GROUP BY v.vehicle_id, v.registration_number, o.owner_name, v.vehicle_type
HAVING total_sessions > 1
ORDER BY total_sessions DESC;

-- -----------------------------------------------------------
-- QUERY 19: Payment method distribution
-- -----------------------------------------------------------
SELECT
    payment_method,
    COUNT(payment_id)  AS transaction_count,
    SUM(amount)        AS total_collected,
    ROUND(AVG(amount), 2) AS avg_transaction
FROM Payment
WHERE payment_status = 'Completed'
GROUP BY payment_method
ORDER BY total_collected DESC;

-- -----------------------------------------------------------
-- QUERY 20: Monthly revenue summary
-- -----------------------------------------------------------
SELECT
    YEAR(payment_date)  AS yr,
    MONTH(payment_date) AS mo,
    MONTHNAME(payment_date) AS month_name,
    COUNT(payment_id)   AS transactions,
    SUM(amount)         AS monthly_revenue
FROM Payment
WHERE payment_status = 'Completed'
GROUP BY YEAR(payment_date), MONTH(payment_date)
ORDER BY yr DESC, mo DESC;

-- -----------------------------------------------------------
-- VIEW demonstration: active_parking_view
-- -----------------------------------------------------------
SELECT * FROM active_parking_view;

-- -----------------------------------------------------------
-- TRIGGER demonstration:
-- Insert a new parking record → trigger sets slot to 'Occupied'
-- Check slot status before and after.
-- -----------------------------------------------------------
-- Step 1: Check a currently available slot
SELECT slot_id, slot_number, slot_status FROM Parking_Slot WHERE slot_id = 11;

-- Step 2: Insert new parking record for slot 11
INSERT INTO Parking_Record (vehicle_id, slot_id, entry_time, parking_status)
VALUES (11, 11, NOW(), 'Active');

-- Step 3: Confirm slot is now 'Occupied' (trigger fired)
SELECT slot_id, slot_number, slot_status FROM Parking_Slot WHERE slot_id = 11;

-- Clean up demo record
SET @demo_id = LAST_INSERT_ID();
UPDATE Parking_Record SET parking_status = 'Completed', exit_time = NOW() WHERE parking_id = @demo_id;

-- Step 4: Confirm slot is 'Available' again (trigger fired on update)
SELECT slot_id, slot_number, slot_status FROM Parking_Slot WHERE slot_id = 11;
