"""
Allocation Service
Handles slot suggestions and atomic slot allocation using DB transactions.
Uses PyMySQL (MariaDB compatible).
"""

import pymysql
from services.db import get_db, query


def get_available_slots(vehicle_type: str, lot_id=None) -> list:
    """Return available slots matching vehicle_type, optionally filtered by lot."""
    sql = """
        SELECT ps.slot_id, ps.slot_number, ps.slot_type,
               ps.floor_number, pl.lot_name, pl.location, pl.lot_id
        FROM Parking_Slot ps
        JOIN Parking_Lot  pl ON ps.lot_id = pl.lot_id
        WHERE ps.slot_status = 'Available'
          AND ps.slot_type   = %s
          AND pl.status      = 'Active'
    """
    params = [vehicle_type]
    if lot_id:
        sql += " AND ps.lot_id = %s"
        params.append(lot_id)
    sql += " ORDER BY pl.lot_name, ps.floor_number, ps.slot_number"
    return query(sql, params, fetchall=True)


def suggest_slot(vehicle_type: str, lot_id=None) -> dict:
    """Return the first available matching slot."""
    slots = get_available_slots(vehicle_type, lot_id)
    return slots[0] if slots else None


def allocate_slot(vehicle_id: int, slot_id: int) -> dict:
    """
    Atomically allocate a slot to a vehicle.
    Uses SELECT ... FOR UPDATE to prevent double-booking.
    Returns the new parking_id on success, or raises ValueError on conflict.
    """
    db = get_db()
    cursor = db.cursor()

    try:
        # 1. Lock the slot row
        cursor.execute(
            "SELECT slot_id, slot_status FROM Parking_Slot WHERE slot_id = %s FOR UPDATE",
            (slot_id,),
        )
        slot = cursor.fetchone()
        if not slot or slot["slot_status"] != "Available":
            db.rollback()
            raise ValueError("Slot is not available. Please choose another slot.")

        # 2. Check vehicle has no active session
        cursor.execute(
            """
            SELECT parking_id FROM Parking_Record
            WHERE vehicle_id = %s AND parking_status = 'Active'
            LIMIT 1
            """,
            (vehicle_id,),
        )
        active = cursor.fetchone()
        if active:
            db.rollback()
            raise ValueError("This vehicle already has an active parking session.")

        # 3. Insert Parking_Record (trigger will update slot to 'Occupied')
        cursor.execute(
            """
            INSERT INTO Parking_Record (vehicle_id, slot_id, entry_time, parking_status)
            VALUES (%s, %s, NOW(), 'Active')
            """,
            (vehicle_id, slot_id),
        )
        parking_id = cursor.lastrowid
        db.commit()
        return {"parking_id": parking_id}

    except pymysql.Error:
        db.rollback()
        raise
    except ValueError:
        raise
    finally:
        cursor.close()
