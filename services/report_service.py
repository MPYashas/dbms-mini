"""
Report Service - aggregates data for dashboard and reports module.
"""

from services.db import query


def dashboard_stats() -> dict:
    total_lots   = query("SELECT COUNT(*) AS n FROM Parking_Lot WHERE status='Active'", fetchone=True)["n"]
    total_slots  = query("SELECT COUNT(*) AS n FROM Parking_Slot", fetchone=True)["n"]
    available    = query("SELECT COUNT(*) AS n FROM Parking_Slot WHERE slot_status='Available'", fetchone=True)["n"]
    occupied     = query("SELECT COUNT(*) AS n FROM Parking_Slot WHERE slot_status='Occupied'", fetchone=True)["n"]
    active_sess  = query("SELECT COUNT(*) AS n FROM Parking_Record WHERE parking_status='Active'", fetchone=True)["n"]
    today_sess   = query(
        "SELECT COUNT(*) AS n FROM Parking_Record WHERE DATE(entry_time)=CURDATE()",
        fetchone=True)["n"]
    total_rev    = query(
        "SELECT COALESCE(SUM(amount),0) AS r FROM Payment WHERE payment_status='Completed'",
        fetchone=True)["r"]
    today_rev    = query(
        "SELECT COALESCE(SUM(amount),0) AS r FROM Payment WHERE payment_status='Completed' AND DATE(payment_date)=CURDATE()",
        fetchone=True)["r"]

    return {
        "total_lots":   total_lots,
        "total_slots":  total_slots,
        "available":    available,
        "occupied":     occupied,
        "active_sessions": active_sess,
        "today_sessions":  today_sess,
        "total_revenue":   float(total_rev),
        "today_revenue":   float(today_rev),
    }


def daily_revenue(days: int = 30) -> list:
    return query(
        """
        SELECT DATE(payment_date) AS revenue_date,
               COUNT(payment_id)  AS transactions,
               SUM(amount)        AS total
        FROM Payment
        WHERE payment_status='Completed'
          AND payment_date >= CURDATE() - INTERVAL %s DAY
        GROUP BY DATE(payment_date)
        ORDER BY revenue_date
        """,
        (days,),
        fetchall=True,
    )


def monthly_revenue() -> list:
    return query(
        """
        SELECT YEAR(payment_date)  AS yr,
               MONTH(payment_date) AS mo,
               MONTHNAME(payment_date) AS month_name,
               SUM(amount)        AS total,
               COUNT(payment_id)  AS transactions
        FROM Payment
        WHERE payment_status='Completed'
        GROUP BY yr, mo
        ORDER BY yr DESC, mo DESC
        LIMIT 12
        """,
        fetchall=True,
    )


def vehicle_type_stats() -> list:
    return query(
        """
        SELECT v.vehicle_type,
               COUNT(pr.parking_id)     AS sessions,
               COALESCE(SUM(pr.total_amount),0) AS revenue
        FROM Parking_Record pr
        JOIN Vehicle v ON pr.vehicle_id = v.vehicle_id
        WHERE pr.parking_status = 'Completed'
        GROUP BY v.vehicle_type
        """,
        fetchall=True,
    )


def peak_hours() -> list:
    return query(
        """
        SELECT HOUR(entry_time) AS hr,
               COUNT(parking_id) AS cnt
        FROM Parking_Record
        GROUP BY HOUR(entry_time)
        ORDER BY hr
        """,
        fetchall=True,
    )


def lot_revenue() -> list:
    return query(
        """
        SELECT pl.lot_name,
               COUNT(pr.parking_id)          AS sessions,
               COALESCE(SUM(pr.total_amount),0) AS revenue
        FROM Parking_Lot pl
        JOIN Parking_Slot   ps ON pl.lot_id    = ps.lot_id
        JOIN Parking_Record pr ON ps.slot_id   = pr.slot_id
        WHERE pr.parking_status = 'Completed'
        GROUP BY pl.lot_id, pl.lot_name
        ORDER BY revenue DESC
        """,
        fetchall=True,
    )


def payment_method_stats() -> list:
    return query(
        """
        SELECT payment_method,
               COUNT(payment_id) AS cnt,
               SUM(amount)       AS total
        FROM Payment
        WHERE payment_status='Completed'
        GROUP BY payment_method
        """,
        fetchall=True,
    )


def occupancy_percent() -> float:
    row = query(
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN slot_status='Occupied' THEN 1 ELSE 0 END) AS occ
        FROM Parking_Slot
        """,
        fetchone=True,
    )
    if row["total"] == 0:
        return 0.0
    return round(row["occ"] / row["total"] * 100, 1)
