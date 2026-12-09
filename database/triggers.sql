-- =============================================================
-- Smart Parking Management System - Triggers & Views
-- =============================================================

USE smart_parking_db;

-- -----------------------------------------------------------
-- TRIGGER 1: trg_slot_occupied_on_entry
-- When a new Parking_Record with status 'Active' is inserted,
-- automatically set the corresponding slot to 'Occupied'.
-- -----------------------------------------------------------
DROP TRIGGER IF EXISTS trg_slot_occupied_on_entry;

DELIMITER $$
CREATE TRIGGER trg_slot_occupied_on_entry
AFTER INSERT ON Parking_Record
FOR EACH ROW
BEGIN
    IF NEW.parking_status = 'Active' THEN
        UPDATE Parking_Slot
        SET slot_status = 'Occupied'
        WHERE slot_id = NEW.slot_id;
    END IF;
END$$
DELIMITER ;

-- -----------------------------------------------------------
-- TRIGGER 2: trg_slot_available_on_exit
-- When a Parking_Record is updated to status 'Completed',
-- automatically set the corresponding slot back to 'Available'.
-- -----------------------------------------------------------
DROP TRIGGER IF EXISTS trg_slot_available_on_exit;

DELIMITER $$
CREATE TRIGGER trg_slot_available_on_exit
AFTER UPDATE ON Parking_Record
FOR EACH ROW
BEGIN
    IF OLD.parking_status = 'Active' AND NEW.parking_status = 'Completed' THEN
        UPDATE Parking_Slot
        SET slot_status = 'Available'
        WHERE slot_id = NEW.slot_id;
    END IF;
END$$
DELIMITER ;
