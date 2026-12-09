"""
Payments management routes.
"""

from flask import Blueprint, render_template, request, jsonify
from routes.auth import login_required
from services.db import query

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/")
@login_required
def list_payments():
    date_from = request.args.get("date_from", "")
    date_to   = request.args.get("date_to", "")
    method    = request.args.get("method", "")
    status    = request.args.get("status", "")

    sql = """
        SELECT pay.*, pr.parking_id, v.registration_number, o.owner_name
        FROM Payment pay
        JOIN Parking_Record pr ON pay.parking_id = pr.parking_id
        JOIN Vehicle        v  ON pr.vehicle_id  = v.vehicle_id
        JOIN Owner          o  ON v.owner_id     = o.owner_id
        WHERE 1=1
    """
    params = []
    if date_from:
        sql += " AND DATE(pay.payment_date) >= %s"
        params.append(date_from)
    if date_to:
        sql += " AND DATE(pay.payment_date) <= %s"
        params.append(date_to)
    if method:
        sql += " AND pay.payment_method = %s"
        params.append(method)
    if status:
        sql += " AND pay.payment_status = %s"
        params.append(status)
    sql += " ORDER BY pay.payment_date DESC"

    payments = query(sql, params, fetchall=True)
    total = sum(float(p["amount"]) for p in payments if p["payment_status"] == "Completed")

    return render_template("payments.html", payments=payments, total=total,
                           date_from=date_from, date_to=date_to,
                           method=method, status=status)
