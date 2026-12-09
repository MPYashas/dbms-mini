-- =============================================================
-- Smart Parking Management System - SQL Views
-- =============================================================

USE smart_parking_db;

-- -----------------------------------------------------------
-- VIEW: active_parking_view
-- Displays all currently active parking sessions with full
-- vehicle, owner, slot, and lot information.
-- Used in the Active Parking and Dashboard modules.
-- -----------------------------------------------------------
DROP VIEW IF EXISTS active_parking_view;

CREATE VIEW active_parking_view AS
SELECT
    pr.parking_id,
    v.registration_number,
    o.owner_name,
    o.phone_number,
    v.vehicle_type,
    v.vehicle_model,
    ps.slot_number,
    pl.lot_name,
    pl.location     AS lot_location,
    ps.floor_number,
    pr.entry_time,
    TIMESTAMPDIFF(MINUTE, pr.entry_time, NOW()) AS duration_minutes,
    pr.parking_status
FROM Parking_Record pr
JOIN Vehicle       v  ON pr.vehicle_id = v.vehicle_id
JOIN Owner         o  ON v.owner_id    = o.owner_id
JOIN Parking_Slot  ps ON pr.slot_id    = ps.slot_id
JOIN Parking_Lot   pl ON ps.lot_id     = pl.lot_id
WHERE pr.parking_status = 'Active';

-- -----------------------------------------------------------
-- VIEW: completed_parking_view
-- Full history of completed sessions with payment summary.
-- -----------------------------------------------------------
DROP VIEW IF EXISTS completed_parking_view;

CREATE VIEW completed_parking_view AS
SELECT
    pr.parking_id,
    v.registration_number,
    o.owner_name,
    o.phone_number,
    v.vehicle_type,
    ps.slot_number,
    pl.lot_name,
    pr.entry_time,
    pr.exit_time,
    pr.parking_duration,
    pr.total_amount,
    pr.parking_status,
    pay.payment_method,
    pay.payment_status,
    pay.transaction_reference
FROM Parking_Record pr
JOIN Vehicle       v   ON pr.vehicle_id  = v.vehicle_id
JOIN Owner         o   ON v.owner_id     = o.owner_id
JOIN Parking_Slot  ps  ON pr.slot_id     = ps.slot_id
JOIN Parking_Lot   pl  ON ps.lot_id      = pl.lot_id
LEFT JOIN Payment  pay ON pr.parking_id  = pay.parking_id
                       AND pay.payment_status = 'Completed';
