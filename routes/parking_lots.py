"""
Parking Lot management routes.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from routes.auth import login_required, admin_required
from services.db import query

parking_lots_bp = Blueprint("parking_lots", __name__)


@parking_lots_bp.route("/")
@login_required
def list_lots():
    lots = query(
        """
        SELECT pl.*,
               COUNT(ps.slot_id)                                            AS slot_count,
               SUM(CASE WHEN ps.slot_status='Available'    THEN 1 ELSE 0 END) AS available,
               SUM(CASE WHEN ps.slot_status='Occupied'     THEN 1 ELSE 0 END) AS occupied,
               SUM(CASE WHEN ps.slot_status='Maintenance'  THEN 1 ELSE 0 END) AS maintenance
        FROM Parking_Lot pl
        LEFT JOIN Parking_Slot ps ON pl.lot_id = ps.lot_id
        GROUP BY pl.lot_id
        ORDER BY pl.lot_name
        """,
        fetchall=True,
    )
    return render_template("parking_lots.html", lots=lots)


@parking_lots_bp.route("/add", methods=["POST"])
@login_required
@admin_required
def add_lot():
    name     = request.form.get("lot_name", "").strip()
    location = request.form.get("location", "").strip()
    capacity = request.form.get("total_capacity", "0").strip()
    opening  = request.form.get("opening_time", "00:00").strip()
    closing  = request.form.get("closing_time", "23:59").strip()
    status   = request.form.get("status", "Active").strip()

    if not all([name, location, capacity]):
        flash("Lot name, location, and capacity are required.", "danger")
        return redirect(url_for("parking_lots.list_lots"))

    try:
        capacity = int(capacity)
        if capacity <= 0:
            raise ValueError
    except ValueError:
        flash("Capacity must be a positive integer.", "danger")
        return redirect(url_for("parking_lots.list_lots"))

    query(
        "INSERT INTO Parking_Lot (lot_name, location, total_capacity, opening_time, closing_time, status) "
        "VALUES (%s,%s,%s,%s,%s,%s)",
        (name, location, capacity, opening, closing, status), commit=True
    )
    flash(f"Parking lot '{name}' added successfully.", "success")
    return redirect(url_for("parking_lots.list_lots"))


@parking_lots_bp.route("/<int:lot_id>/edit", methods=["POST"])
@login_required
@admin_required
def edit_lot(lot_id):
    name     = request.form.get("lot_name", "").strip()
    location = request.form.get("location", "").strip()
    capacity = request.form.get("total_capacity", "0").strip()
    opening  = request.form.get("opening_time", "00:00").strip()
    closing  = request.form.get("closing_time", "23:59").strip()
    status   = request.form.get("status", "Active").strip()

    try:
        capacity = int(capacity)
    except ValueError:
        flash("Invalid capacity.", "danger")
        return redirect(url_for("parking_lots.list_lots"))

    query(
        "UPDATE Parking_Lot SET lot_name=%s, location=%s, total_capacity=%s, "
        "opening_time=%s, closing_time=%s, status=%s WHERE lot_id=%s",
        (name, location, capacity, opening, closing, status, lot_id), commit=True
    )
    flash("Parking lot updated.", "success")
    return redirect(url_for("parking_lots.list_lots"))
