"""
Vehicle management routes.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from routes.auth import login_required
from services.db import query

vehicles_bp = Blueprint("vehicles", __name__)

VEHICLE_TYPES = ["Two Wheeler", "Four Wheeler", "Heavy Vehicle"]


@vehicles_bp.route("/")
@login_required
def list_vehicles():
    search = request.args.get("q", "").strip()
    if search:
        vehicles = query(
            """
            SELECT v.*, o.owner_name, o.phone_number
            FROM Vehicle v JOIN Owner o ON v.owner_id = o.owner_id
            WHERE v.registration_number LIKE %s
               OR o.owner_name LIKE %s
               OR v.vehicle_type LIKE %s
            ORDER BY v.registration_number
            """,
            (f"%{search}%", f"%{search}%", f"%{search}%"),
            fetchall=True,
        )
    else:
        vehicles = query(
            """
            SELECT v.*, o.owner_name, o.phone_number
            FROM Vehicle v JOIN Owner o ON v.owner_id = o.owner_id
            ORDER BY v.registration_number
            """,
            fetchall=True,
        )
    owners = query("SELECT owner_id, owner_name, phone_number FROM Owner ORDER BY owner_name",
                   fetchall=True)
    return render_template("vehicles.html", vehicles=vehicles,
                           owners=owners, search=search, vehicle_types=VEHICLE_TYPES)


@vehicles_bp.route("/add", methods=["POST"])
@login_required
def add_vehicle():
    owner_id = request.form.get("owner_id")
    reg      = request.form.get("registration_number", "").strip().upper()
    vtype    = request.form.get("vehicle_type", "").strip()
    model    = request.form.get("vehicle_model", "").strip()
    color    = request.form.get("vehicle_color", "").strip()

    if not all([owner_id, reg, vtype]):
        flash("Owner, registration number, and vehicle type are required.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    if vtype not in VEHICLE_TYPES:
        flash("Invalid vehicle type.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    dup = query("SELECT vehicle_id FROM Vehicle WHERE registration_number=%s", (reg,), fetchone=True)
    if dup:
        flash(f"Registration number {reg} is already registered.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    query(
        "INSERT INTO Vehicle (owner_id, registration_number, vehicle_type, vehicle_model, vehicle_color) "
        "VALUES (%s,%s,%s,%s,%s)",
        (owner_id, reg, vtype, model, color), commit=True
    )
    flash(f"Vehicle {reg} registered successfully.", "success")
    return redirect(url_for("vehicles.list_vehicles"))


@vehicles_bp.route("/<int:vehicle_id>/edit", methods=["POST"])
@login_required
def edit_vehicle(vehicle_id):
    owner_id = request.form.get("owner_id")
    reg      = request.form.get("registration_number", "").strip().upper()
    vtype    = request.form.get("vehicle_type", "").strip()
    model    = request.form.get("vehicle_model", "").strip()
    color    = request.form.get("vehicle_color", "").strip()

    dup = query(
        "SELECT vehicle_id FROM Vehicle WHERE registration_number=%s AND vehicle_id != %s",
        (reg, vehicle_id), fetchone=True
    )
    if dup:
        flash(f"Registration {reg} already belongs to another vehicle.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    query(
        "UPDATE Vehicle SET owner_id=%s, registration_number=%s, vehicle_type=%s, "
        "vehicle_model=%s, vehicle_color=%s WHERE vehicle_id=%s",
        (owner_id, reg, vtype, model, color, vehicle_id), commit=True
    )
    flash("Vehicle updated successfully.", "success")
    return redirect(url_for("vehicles.list_vehicles"))


@vehicles_bp.route("/<int:vehicle_id>/history")
@login_required
def vehicle_history(vehicle_id):
    vehicle = query(
        "SELECT v.*, o.owner_name FROM Vehicle v JOIN Owner o ON v.owner_id=o.owner_id WHERE vehicle_id=%s",
        (vehicle_id,), fetchone=True
    )
    if not vehicle:
        flash("Vehicle not found.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))
    history = query(
        """
        SELECT pr.*, ps.slot_number, pl.lot_name, pay.payment_method, pay.payment_status
        FROM Parking_Record pr
        JOIN Parking_Slot ps ON pr.slot_id    = ps.slot_id
        JOIN Parking_Lot  pl ON ps.lot_id     = pl.lot_id
        LEFT JOIN Payment pay ON pr.parking_id = pay.parking_id
        WHERE pr.vehicle_id = %s
        ORDER BY pr.entry_time DESC
        """,
        (vehicle_id,), fetchall=True
    )
    return render_template("vehicle_history.html", vehicle=vehicle, history=history)


@vehicles_bp.route("/api/search")
@login_required
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    vehicles = query(
        """
        SELECT v.vehicle_id, v.registration_number, v.vehicle_type, v.vehicle_model,
               o.owner_name, o.phone_number, o.owner_id
        FROM Vehicle v JOIN Owner o ON v.owner_id = o.owner_id
        WHERE v.registration_number LIKE %s LIMIT 10
        """,
        (f"%{q}%",), fetchall=True
    )
    return jsonify(vehicles)
