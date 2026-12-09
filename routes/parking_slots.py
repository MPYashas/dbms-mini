"""
Parking Slot management routes.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from routes.auth import login_required, admin_required
from services.db import query

parking_slots_bp = Blueprint("parking_slots", __name__)

SLOT_TYPES    = ["Two Wheeler", "Four Wheeler", "Heavy Vehicle"]
SLOT_STATUSES = ["Available", "Occupied", "Maintenance"]


@parking_slots_bp.route("/")
@login_required
def list_slots():
    lot_id  = request.args.get("lot_id")
    stype   = request.args.get("slot_type")
    sstatus = request.args.get("slot_status")

    sql = """
        SELECT ps.*, pl.lot_name
        FROM Parking_Slot ps
        JOIN Parking_Lot  pl ON ps.lot_id = pl.lot_id
        WHERE 1=1
    """
    params = []
    if lot_id:
        sql += " AND ps.lot_id = %s"
        params.append(lot_id)
    if stype:
        sql += " AND ps.slot_type = %s"
        params.append(stype)
    if sstatus:
        sql += " AND ps.slot_status = %s"
        params.append(sstatus)
    sql += " ORDER BY pl.lot_name, ps.floor_number, ps.slot_number"

    slots = query(sql, params, fetchall=True)
    lots  = query("SELECT lot_id, lot_name FROM Parking_Lot ORDER BY lot_name", fetchall=True)
    return render_template("parking_slots.html", slots=slots, lots=lots,
                           slot_types=SLOT_TYPES, slot_statuses=SLOT_STATUSES,
                           filter_lot=lot_id, filter_type=stype, filter_status=sstatus)


@parking_slots_bp.route("/add", methods=["POST"])
@login_required
@admin_required
def add_slot():
    lot_id  = request.form.get("lot_id")
    number  = request.form.get("slot_number", "").strip().upper()
    stype   = request.form.get("slot_type", "").strip()
    floor   = request.form.get("floor_number", "1").strip()
    status  = request.form.get("slot_status", "Available").strip()

    if not all([lot_id, number, stype]):
        flash("Lot, slot number, and type are required.", "danger")
        return redirect(url_for("parking_slots.list_slots"))

    dup = query(
        "SELECT slot_id FROM Parking_Slot WHERE lot_id=%s AND slot_number=%s",
        (lot_id, number), fetchone=True
    )
    if dup:
        flash(f"Slot {number} already exists in this lot.", "danger")
        return redirect(url_for("parking_slots.list_slots"))

    query(
        "INSERT INTO Parking_Slot (lot_id, slot_number, slot_type, slot_status, floor_number) "
        "VALUES (%s,%s,%s,%s,%s)",
        (lot_id, number, stype, status, int(floor)), commit=True
    )
    flash(f"Slot {number} added.", "success")
    return redirect(url_for("parking_slots.list_slots"))


@parking_slots_bp.route("/<int:slot_id>/edit", methods=["POST"])
@login_required
@admin_required
def edit_slot(slot_id):
    number  = request.form.get("slot_number", "").strip().upper()
    stype   = request.form.get("slot_type", "").strip()
    sstatus = request.form.get("slot_status", "Available").strip()
    floor   = request.form.get("floor_number", "1").strip()

    # Can't manually mark as Occupied
    if sstatus == "Occupied":
        flash("Cannot manually set a slot to Occupied. Use vehicle entry.", "danger")
        return redirect(url_for("parking_slots.list_slots"))

    # Prevent setting to Maintenance if slot has active session
    if sstatus == "Maintenance":
        active = query(
            "SELECT parking_id FROM Parking_Record WHERE slot_id=%s AND parking_status='Active'",
            (slot_id,), fetchone=True
        )
        if active:
            flash("Cannot set slot to Maintenance while it has an active session.", "danger")
            return redirect(url_for("parking_slots.list_slots"))

    query(
        "UPDATE Parking_Slot SET slot_number=%s, slot_type=%s, slot_status=%s, floor_number=%s "
        "WHERE slot_id=%s",
        (number, stype, sstatus, int(floor), slot_id), commit=True
    )
    flash("Slot updated.", "success")
    return redirect(url_for("parking_slots.list_slots"))


@parking_slots_bp.route("/api/available")
@login_required
def api_available():
    vtype  = request.args.get("vehicle_type", "")
    lot_id = request.args.get("lot_id")
    from services.allocation_service import get_available_slots
    slots = get_available_slots(vtype, lot_id)
    return jsonify(slots)
