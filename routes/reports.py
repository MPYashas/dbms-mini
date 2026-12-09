"""
Reports and analytics routes.
Includes SQL demonstration page.
"""

from flask import Blueprint, render_template, jsonify, request, session
from routes.auth import login_required, admin_required
from services.db import query
from services import report_service

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/")
@login_required
def reports():
    daily   = report_service.daily_revenue(30)
    monthly = report_service.monthly_revenue()
    vtype   = report_service.vehicle_type_stats()
    peak    = report_service.peak_hours()
    lot_rev = report_service.lot_revenue()
    pay_meth= report_service.payment_method_stats()
    occ_pct = report_service.occupancy_percent()

    # Serialise Decimal / date objects for JSON embedding in template
    def to_serialisable(rows):
        result = []
        for r in rows:
            row = {}
            for k, v in r.items():
                if hasattr(v, "isoformat"):
                    row[k] = v.isoformat()
                else:
                    row[k] = float(v) if hasattr(v, "__float__") else v
            result.append(row)
        return result

    return render_template(
        "reports.html",
        daily   = to_serialisable(daily),
        monthly = to_serialisable(monthly),
        vtype   = to_serialisable(vtype),
        peak    = to_serialisable(peak),
        lot_rev = to_serialisable(lot_rev),
        pay_meth= to_serialisable(pay_meth),
        occ_pct = occ_pct,
    )


# ---- SQL DEMONSTRATION (admin only, predefined queries) ----

DEMO_QUERIES = {
    "q1":  ("Display all registered vehicles",
            """SELECT v.registration_number, v.vehicle_type, v.vehicle_model,
                      v.vehicle_color, o.owner_name, o.phone_number
               FROM Vehicle v JOIN Owner o ON v.owner_id = o.owner_id
               ORDER BY v.registration_number"""),
    "q5":  ("INNER JOIN - Owner and Vehicle",
            """SELECT o.owner_name, o.phone_number, v.registration_number,
                      v.vehicle_type, v.vehicle_model
               FROM Owner o INNER JOIN Vehicle v ON o.owner_id = v.owner_id
               ORDER BY o.owner_name"""),
    "q6":  ("Multi-table JOIN - Vehicle + Parking_Record + Parking_Slot",
            """SELECT pr.parking_id, v.registration_number, o.owner_name,
                      ps.slot_number, pl.lot_name, pr.entry_time,
                      pr.exit_time, pr.total_amount, pr.parking_status
               FROM Parking_Record pr
               JOIN Vehicle v ON pr.vehicle_id=v.vehicle_id
               JOIN Owner o ON v.owner_id=o.owner_id
               JOIN Parking_Slot ps ON pr.slot_id=ps.slot_id
               JOIN Parking_Lot pl ON ps.lot_id=pl.lot_id
               ORDER BY pr.entry_time DESC LIMIT 20"""),
    "q7":  ("LEFT JOIN - Vehicles never parked",
            """SELECT v.registration_number, v.vehicle_type, o.owner_name
               FROM Vehicle v
               LEFT JOIN Parking_Record pr ON v.vehicle_id=pr.vehicle_id
               LEFT JOIN Owner o ON v.owner_id=o.owner_id
               WHERE pr.parking_id IS NULL"""),
    "q8":  ("Subquery - Above-average spending vehicles",
            """SELECT v.registration_number, o.owner_name,
                      SUM(pr.total_amount) AS total_spent
               FROM Vehicle v
               JOIN Owner o ON v.owner_id=o.owner_id
               JOIN Parking_Record pr ON v.vehicle_id=pr.vehicle_id
               WHERE pr.parking_status='Completed'
               GROUP BY v.vehicle_id
               HAVING SUM(pr.total_amount) > (
                   SELECT AVG(s) FROM (
                       SELECT SUM(total_amount) AS s FROM Parking_Record
                       WHERE parking_status='Completed' GROUP BY vehicle_id
                   ) t
               ) ORDER BY total_spent DESC"""),
    "q9":  ("Daily revenue aggregation",
            """SELECT DATE(payment_date) AS date,
                      COUNT(*) AS transactions, SUM(amount) AS revenue
               FROM Payment WHERE payment_status='Completed'
               GROUP BY DATE(payment_date) ORDER BY date DESC"""),
    "q10": ("GROUP BY - Sessions per vehicle type",
            """SELECT v.vehicle_type, COUNT(pr.parking_id) AS sessions,
                      SUM(pr.total_amount) AS revenue,
                      ROUND(AVG(pr.parking_duration),2) AS avg_hours
               FROM Vehicle v JOIN Parking_Record pr ON v.vehicle_id=pr.vehicle_id
               WHERE pr.parking_status='Completed'
               GROUP BY v.vehicle_type"""),
    "q11": ("HAVING - Lots with occupancy > 20%",
            """SELECT pl.lot_name,
                      COUNT(ps.slot_id) AS total,
                      SUM(CASE WHEN ps.slot_status='Occupied' THEN 1 ELSE 0 END) AS occupied,
                      ROUND(SUM(CASE WHEN ps.slot_status='Occupied' THEN 1 ELSE 0 END)
                            /COUNT(ps.slot_id)*100,1) AS pct
               FROM Parking_Lot pl JOIN Parking_Slot ps ON pl.lot_id=ps.lot_id
               GROUP BY pl.lot_id HAVING pct > 20"""),
    "q12": ("Available slots",
            """SELECT pl.lot_name, ps.slot_number, ps.slot_type, ps.floor_number
               FROM Parking_Slot ps JOIN Parking_Lot pl ON ps.lot_id=pl.lot_id
               WHERE ps.slot_status='Available' ORDER BY pl.lot_name, ps.slot_number"""),
    "q13": ("Most frequently used slots",
            """SELECT ps.slot_number, pl.lot_name, COUNT(pr.parking_id) AS uses
               FROM Parking_Slot ps
               JOIN Parking_Lot pl ON ps.lot_id=pl.lot_id
               LEFT JOIN Parking_Record pr ON ps.slot_id=pr.slot_id
               GROUP BY ps.slot_id ORDER BY uses DESC LIMIT 10"""),
    "q14": ("Peak parking hours",
            """SELECT HOUR(entry_time) AS hr, COUNT(*) AS vehicles
               FROM Parking_Record GROUP BY HOUR(entry_time) ORDER BY hr"""),
    "q15": ("Lot generating highest revenue",
            """SELECT pl.lot_name, COUNT(pr.parking_id) AS sessions,
                      SUM(pr.total_amount) AS revenue
               FROM Parking_Lot pl
               JOIN Parking_Slot ps ON pl.lot_id=ps.lot_id
               JOIN Parking_Record pr ON ps.slot_id=pr.slot_id
               WHERE pr.parking_status='Completed'
               GROUP BY pl.lot_id ORDER BY revenue DESC"""),
    "q16": ("Average parking duration by type",
            """SELECT v.vehicle_type,
                      ROUND(AVG(pr.parking_duration),2) AS avg_hours
               FROM Vehicle v JOIN Parking_Record pr ON v.vehicle_id=pr.vehicle_id
               WHERE pr.parking_status='Completed'
               GROUP BY v.vehicle_type"""),
    "q17": ("Owners with multiple vehicles",
            """SELECT o.owner_name, o.phone_number, COUNT(v.vehicle_id) AS cnt
               FROM Owner o JOIN Vehicle v ON o.owner_id=v.owner_id
               GROUP BY o.owner_id HAVING cnt > 1 ORDER BY cnt DESC"""),
    "q18": ("Vehicles with multiple sessions",
            """SELECT v.registration_number, o.owner_name,
                      COUNT(pr.parking_id) AS sessions
               FROM Vehicle v
               JOIN Owner o ON v.owner_id=o.owner_id
               JOIN Parking_Record pr ON v.vehicle_id=pr.vehicle_id
               GROUP BY v.vehicle_id HAVING sessions > 1
               ORDER BY sessions DESC"""),
    "view_active": ("VIEW: active_parking_view",
                    "SELECT * FROM active_parking_view"),
    "view_completed": ("VIEW: completed_parking_view",
                       "SELECT * FROM completed_parking_view LIMIT 20"),
}


@reports_bp.route("/sql")
@login_required
@admin_required
def sql_demo():
    return render_template("sql_demo.html", queries=DEMO_QUERIES)


@reports_bp.route("/sql/run/<query_key>")
@login_required
@admin_required
def run_sql_demo(query_key):
    if query_key not in DEMO_QUERIES:
        return jsonify({"error": "Invalid query key."})
    label, sql = DEMO_QUERIES[query_key]
    try:
        rows = query(sql, fetchall=True)
        # Convert non-serialisable types
        clean = []
        for row in rows:
            r = {}
            for k, v in row.items():
                if hasattr(v, "isoformat"):
                    r[k] = v.isoformat()
                elif hasattr(v, "__float__"):
                    r[k] = float(v)
                else:
                    r[k] = v
            clean.append(r)
        return jsonify({"label": label, "rows": clean})
    except Exception as e:
        return jsonify({"error": str(e)})
