"""
Owner management routes.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from routes.auth import login_required
from services.db import query, get_db

owners_bp = Blueprint("owners", __name__)


@owners_bp.route("/")
@login_required
def list_owners():
    search = request.args.get("q", "").strip()
    if search:
        owners = query(
            """
            SELECT o.*, COUNT(v.vehicle_id) AS vehicle_count
            FROM Owner o
            LEFT JOIN Vehicle v ON o.owner_id = v.owner_id
            WHERE o.owner_name LIKE %s
               OR o.phone_number LIKE %s
               OR o.owner_id = %s
            GROUP BY o.owner_id
            ORDER BY o.owner_name
            """,
            (f"%{search}%", f"%{search}%", search if search.isdigit() else -1),
            fetchall=True,
        )
    else:
        owners = query(
            """
            SELECT o.*, COUNT(v.vehicle_id) AS vehicle_count
            FROM Owner o LEFT JOIN Vehicle v ON o.owner_id = v.owner_id
            GROUP BY o.owner_id ORDER BY o.owner_name
            """,
            fetchall=True,
        )
    return render_template("owners.html", owners=owners, search=search)


@owners_bp.route("/add", methods=["POST"])
@login_required
def add_owner():
    name  = request.form.get("owner_name", "").strip()
    phone = request.form.get("phone_number", "").strip()
    email = request.form.get("email", "").strip()
    addr  = request.form.get("address", "").strip()

    if not all([name, phone, email]):
        flash("Name, phone, and email are required.", "danger")
        return redirect(url_for("owners.list_owners"))

    # duplicate check
    dup = query("SELECT owner_id FROM Owner WHERE phone_number=%s OR email=%s",
                (phone, email), fetchone=True)
    if dup:
        flash("An owner with this phone or email already exists.", "danger")
        return redirect(url_for("owners.list_owners"))

    query(
        "INSERT INTO Owner (owner_name, phone_number, email, address) VALUES (%s,%s,%s,%s)",
        (name, phone, email, addr), commit=True
    )
    flash("Owner registered successfully.", "success")
    return redirect(url_for("owners.list_owners"))


@owners_bp.route("/<int:owner_id>/edit", methods=["POST"])
@login_required
def edit_owner(owner_id):
    name  = request.form.get("owner_name", "").strip()
    phone = request.form.get("phone_number", "").strip()
    email = request.form.get("email", "").strip()
    addr  = request.form.get("address", "").strip()

    if not all([name, phone, email]):
        flash("All fields are required.", "danger")
        return redirect(url_for("owners.list_owners"))

    # duplicate check excluding self
    dup = query(
        "SELECT owner_id FROM Owner WHERE (phone_number=%s OR email=%s) AND owner_id != %s",
        (phone, email, owner_id), fetchone=True
    )
    if dup:
        flash("Phone or email already used by another owner.", "danger")
        return redirect(url_for("owners.list_owners"))

    query(
        "UPDATE Owner SET owner_name=%s, phone_number=%s, email=%s, address=%s WHERE owner_id=%s",
        (name, phone, email, addr, owner_id), commit=True
    )
    flash("Owner updated successfully.", "success")
    return redirect(url_for("owners.list_owners"))


@owners_bp.route("/<int:owner_id>/delete", methods=["POST"])
@login_required
def delete_owner(owner_id):
    # Prevent deletion if owner has vehicles
    vcount = query("SELECT COUNT(*) AS n FROM Vehicle WHERE owner_id=%s",
                   (owner_id,), fetchone=True)["n"]
    if vcount > 0:
        flash("Cannot delete owner with registered vehicles. Remove vehicles first.", "danger")
        return redirect(url_for("owners.list_owners"))

    query("DELETE FROM Owner WHERE owner_id=%s", (owner_id,), commit=True)
    flash("Owner deleted successfully.", "success")
    return redirect(url_for("owners.list_owners"))


@owners_bp.route("/api/search")
@login_required
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    owners = query(
        "SELECT owner_id, owner_name, phone_number, email FROM Owner "
        "WHERE owner_name LIKE %s OR phone_number LIKE %s LIMIT 10",
        (f"%{q}%", f"%{q}%"), fetchall=True
    )
    return jsonify(owners)
