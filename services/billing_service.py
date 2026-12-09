"""
Billing Service
Calculates parking charges based on Pricing_Rules table.
Partial hours are rounded UP to the nearest full hour.
"""

import math
from services.db import query


def get_pricing_rule(vehicle_type: str) -> dict:
    """Fetch the active pricing rule for a vehicle type."""
    rule = query(
        """
        SELECT base_charge, hourly_rate, daily_max_charge
        FROM Pricing_Rules
        WHERE vehicle_type = %s AND is_active = 1
        LIMIT 1
        """,
        (vehicle_type,),
        fetchone=True,
    )
    if not rule:
        # Fallback defaults
        rule = {"base_charge": 20.0, "hourly_rate": 10.0, "daily_max_charge": None}
    return rule


def calculate_charge(vehicle_type: str, duration_hours: float) -> float:
    """
    Calculate the charge for a parking session.
    duration_hours: exact decimal hours (e.g. 1.5 = 1 hr 30 min)
    Rounding rule: partial hours are charged as full hours (ceiling).
    First hour uses base_charge; additional hours use hourly_rate.
    daily_max_charge caps the total (optional).
    """
    rule = get_pricing_rule(vehicle_type)
    base   = float(rule["base_charge"])
    rate   = float(rule["hourly_rate"])
    cap    = float(rule["daily_max_charge"]) if rule["daily_max_charge"] else None

    billed_hours = math.ceil(duration_hours)   # round UP partial hours
    if billed_hours <= 0:
        billed_hours = 1

    if billed_hours == 1:
        charge = base
    else:
        charge = base + (billed_hours - 1) * rate

    if cap and charge > cap:
        charge = cap

    return round(charge, 2)


def compute_session_bill(parking_id: int) -> dict:
    """
    Compute the full bill for an active parking session.
    Returns a dict with duration_hours, total_amount, and vehicle details.
    """
    session = query(
        """
        SELECT pr.parking_id, pr.entry_time, pr.slot_id,
               v.vehicle_type, v.registration_number,
               o.owner_name,
               ps.slot_number, pl.lot_name
        FROM Parking_Record pr
        JOIN Vehicle      v  ON pr.vehicle_id = v.vehicle_id
        JOIN Owner        o  ON v.owner_id    = o.owner_id
        JOIN Parking_Slot ps ON pr.slot_id    = ps.slot_id
        JOIN Parking_Lot  pl ON ps.lot_id     = pl.lot_id
        WHERE pr.parking_id = %s AND pr.parking_status = 'Active'
        """,
        (parking_id,),
        fetchone=True,
    )
    if not session:
        return None

    from datetime import datetime
    entry_time = session["entry_time"]
    now        = datetime.now()
    diff_secs  = (now - entry_time).total_seconds()
    duration_hours = diff_secs / 3600.0

    total_amount = calculate_charge(session["vehicle_type"], duration_hours)

    return {
        **session,
        "duration_hours": round(duration_hours, 4),
        "total_amount":   total_amount,
        "exit_time":      now,
    }
