"""
Parking operations: vehicle entry, exit, active sessions, history.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
import pymysql
from routes.auth import login_required
from services.db import query, get_db
from services.allocation_service import allocate_slot, get_available_slots, suggest_slot
from services.billing_service import compute_session_bill

parking_bp = Blueprint("parking", __name__)


# ---- VEHICLE ENTRY ----

@parking_bp.route("/entry", methods=["GET", "POST"])
@login_required
def entry():
    lots = query("SELECT lot_id, lot_name FROM Parking_Lot WHERE status='Active' ORDER BY lot_name",
                 fetchall=True)
    if request.method == "GET":
        return render_template("entry.html", lots=lots)

    # POST: perform allocation
    vehicle_id = request.form.get("vehicle_id")
    slot_id    = request.form.get("slot_id")

    if not vehicle_id or not slot_id:
        flash("Vehicle and slot selection are required.", "danger")
        return render_template("entry.html", lots=lots)

    try:
        result = allocate_slot(int(vehicle_id), int(slot_id))
        flash(f"Vehicle entry recorded. Parking ID: {result['parking_id']}", "success")
        return redirect(url_for("parking.active_sessions"))
    except ValueError as e:
        flash(str(e), "danger")
        return render_template("entry.html", lots=lots)


@parking_bp.route("/api/suggest_slot")
@login_required
def api_suggest_slot():
    vtype  = request.args.get("vehicle_type", "")
    lot_id = request.args.get("lot_id")
    slot   = suggest_slot(vtype, int(lot_id) if lot_id else None)
    if slot:
        return jsonify({"status": "ok", "slot": slot})
    return jsonify({"status": "none", "message": "No available slot found."})


# ---- VEHICLE EXIT ----

@parking_bp.route("/exit", methods=["GET"])
@login_required
def exit_page():
    return render_template("exit.html")


@parking_bp.route("/api/active_session")
@login_required
def api_active_session():
    reg = request.args.get("reg", "").strip().upper()
    if not reg:
        return jsonify({"error": "Registration number required."})

    vehicle = query(
        "SELECT vehicle_id, registration_number, vehicle_type FROM Vehicle WHERE registration_number=%s",
        (reg,), fetchone=True
    )
    if not vehicle:
        return jsonify({"error": "Vehicle not found."})

    session_row = query(
        "SELECT parking_id FROM Parking_Record WHERE vehicle_id=%s AND parking_status='Active'",
        (vehicle["vehicle_id"],), fetchone=True
    )
    if not session_row:
        return jsonify({"error": "No active session for this vehicle."})

    bill = compute_session_bill(session_row["parking_id"])
    if not bill:
        return jsonify({"error": "Session not found."})

    # Convert datetime objects to strings for JSON serialisation
    bill["entry_time"] = bill["entry_time"].strftime("%Y-%m-%d %H:%M:%S")
    bill["exit_time"]  = bill["exit_time"].strftime("%Y-%m-%d %H:%M:%S")
    return jsonify({"status": "ok", "bill": bill})


@parking_bp.route("/exit/complete", methods=["POST"])
@login_required
def complete_exit():
    parking_id     = request.form.get("parking_id")
    payment_method = request.form.get("payment_method", "Cash")
    payment_status = request.form.get("payment_status", "Completed")
    txn_ref        = request.form.get("transaction_reference", "").strip() or None

    if not parking_id:
        flash("Parking ID is required.", "danger")
        return redirect(url_for("parking.exit_page"))

    bill = compute_session_bill(int(parking_id))
    if not bill:
        flash("Active session not found.", "danger")
        return redirect(url_for("parking.exit_page"))

    db = get_db()
    cursor = db.cursor()
    try:
        # Update Parking_Record (trigger fires → slot becomes Available)
        cursor.execute(
            """
            UPDATE Parking_Record
            SET exit_time=%s, parking_duration=%s, total_amount=%s, parking_status='Completed'
            WHERE parking_id=%s
            """,
            (bill["exit_time"], bill["duration_hours"], bill["total_amount"], parking_id)
        )
        # Insert Payment
        cursor.execute(
            """
            INSERT INTO Payment (parking_id, payment_date, amount, payment_method, payment_status, transaction_reference)
            VALUES (%s, NOW(), %s, %s, %s, %s)
            """,
            (parking_id, bill["total_amount"], payment_method, payment_status, txn_ref)
        )
        db.commit()
        flash(f"Vehicle exited. Amount: ₹{bill['total_amount']}. Payment: {payment_status}.", "success")
    except pymysql.Error as e:
        db.rollback()
        flash(f"Error processing exit: {str(e)}", "danger")
    finally:
        cursor.close()

    return redirect(url_for("parking.active_sessions"))


# ---- ACTIVE SESSIONS ----

@parking_bp.route("/active")
@login_required
def active_sessions():
    sessions = query("SELECT * FROM active_parking_view ORDER BY entry_time", fetchall=True)
    return render_template("active_parking.html", sessions=sessions)


# ---- PARKING HISTORY ----

@parking_bp.route("/history")
@login_required
def history():
    date_from  = request.args.get("date_from", "")
    date_to    = request.args.get("date_to", "")
    reg        = request.args.get("reg", "").strip()
    park_stat  = request.args.get("parking_status", "")
    pay_stat   = request.args.get("payment_status", "")

    sql = """
        SELECT pr.parking_id, v.registration_number, o.owner_name,
               v.vehicle_type, ps.slot_number, pl.lot_name,
               pr.entry_time, pr.exit_time, pr.parking_duration,
               pr.total_amount, pr.parking_status,
               pay.payment_method, pay.payment_status AS payment_status,
               pay.transaction_reference
        FROM Parking_Record pr
        JOIN Vehicle      v   ON pr.vehicle_id = v.vehicle_id
        JOIN Owner        o   ON v.owner_id    = o.owner_id
        JOIN Parking_Slot ps  ON pr.slot_id    = ps.slot_id
        JOIN Parking_Lot  pl  ON ps.lot_id     = pl.lot_id
        LEFT JOIN Payment pay ON pr.parking_id = pay.parking_id
                              AND pay.payment_status = 'Completed'
        WHERE 1=1
    """
    params = []
    if date_from:
        sql += " AND DATE(pr.entry_time) >= %s"
        params.append(date_from)
    if date_to:
        sql += " AND DATE(pr.entry_time) <= %s"
        params.append(date_to)
    if reg:
        sql += " AND v.registration_number LIKE %s"
        params.append(f"%{reg}%")
    if park_stat:
        sql += " AND pr.parking_status = %s"
        params.append(park_stat)
    if pay_stat:
        sql += " AND pay.payment_status = %s"
        params.append(pay_stat)
    sql += " ORDER BY pr.entry_time DESC"

    records = query(sql, params, fetchall=True)
    return render_template("history.html", records=records,
                           date_from=date_from, date_to=date_to,
                           reg=reg, park_stat=park_stat, pay_stat=pay_stat)
