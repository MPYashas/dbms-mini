# Smart Parking Management System

A fully functional DBMS mini-project built with **Python Flask** and **MariaDB**.

---

## Prerequisites

- Python 3.9 or higher
- MariaDB 10.6 or higher (or MySQL 8+)
- pip

---

## Installation & Setup

### Step 1 – Install Python dependencies

```bash
cd smart_parking
pip install -r requirements.txt
```

### Step 2 – Configure the database connection

Open `config.py` and set your MariaDB root password:

```python
DB_PASSWORD = "your_mariadb_password"
```

If your MariaDB runs on a non-default host/port, update `DB_HOST` and `DB_PORT` too.

### Step 3 – Initialise the database

This creates the database, all tables, triggers, views, and sample data:

```bash
python setup_db.py
```

If you need to change the DB password in setup_db.py too, edit the `DB_PASSWORD` variable at the top of that file.

### Step 4 – Run the application

```bash
python app.py
```

The app will be available at: **http://localhost:5000**

---

## Login Credentials

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Administrator |
| operator1 | operator123 | Parking Operator |
| operator2 | operator123 | Parking Operator |

---

## Project Structure

```
smart_parking/
├── app.py                  # Flask application entry point
├── config.py               # Database and app configuration
├── setup_db.py             # One-time database initialisation script
├── requirements.txt        # Python dependencies
│
├── database/
│   ├── schema.sql          # Table definitions, constraints, indexes
│   ├── sample_data.sql     # 10 owners, 15 vehicles, 25+ slots, 23 sessions
│   ├── queries.sql         # 20 academic SQL queries
│   ├── views.sql           # active_parking_view, completed_parking_view
│   └── triggers.sql        # Slot status auto-update triggers
│
├── routes/                 # Flask blueprints (one per module)
│   ├── auth.py
│   ├── owners.py
│   ├── vehicles.py
│   ├── parking_lots.py
│   ├── parking_slots.py
│   ├── parking.py
│   ├── payments.py
│   └── reports.py
│
├── services/               # Business logic layer
│   ├── db.py               # Database connection helper
│   ├── billing_service.py  # Fee calculation
│   ├── allocation_service.py # Slot allocation with locking
│   └── report_service.py   # Analytics queries
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Sidebar + topbar layout
│   ├── login.html
│   ├── dashboard.html
│   ├── owners.html
│   ├── vehicles.html
│   ├── vehicle_history.html
│   ├── parking_lots.html
│   ├── parking_slots.html
│   ├── entry.html
│   ├── exit.html
│   ├── active_parking.html
│   ├── history.html
│   ├── payments.html
│   ├── reports.html
│   └── sql_demo.html
│
├── static/
│   ├── css/style.css
│   └── js/app.js
│
└── documentation/
    ├── project_report.md
    ├── er_diagram.md
    ├── normalization.md
    └── test_cases.md
```

---

## Key Features

- **Role-based access**: Admin vs Operator with route-level guards
- **Atomic slot allocation**: `SELECT ... FOR UPDATE` prevents double-booking
- **Configurable billing**: Pricing_Rules table, ceiling rounding, daily cap
- **Triggers**: Slot status auto-updates on entry/exit
- **SQL Demo page**: 18+ academic queries executable from the browser (admin only)
- **Charts**: Daily revenue, vehicle type distribution, peak hours, payment methods
- **Full CRUD**: Owners, vehicles, lots, slots
- **History filtering**: By date, registration, parking status, payment status

---

## Billing Logic

| Event | Rule |
|---|---|
| Duration | Measured from `entry_time` to `exit_time` in hours |
| Rounding | Partial hours rounded **up** to the next full hour (ceiling) |
| First hour | Charged at `base_charge` |
| Each additional hour | Charged at `hourly_rate` |
| Daily maximum | If `daily_max_charge` is set, total is capped |

**Example** – Four Wheeler, 2.3 hours:
- Ceiling: 3 hours  
- Charge: ₹20 (base) + 2 × ₹10 = **₹40**

---

## Database

- 8 tables, fully normalized to 3NF
- 2 SQL views
- 2 triggers (entry → Occupied, exit → Available)
- Indexes on FK columns and frequently filtered columns
- `ON DELETE RESTRICT` on all FKs preserving transaction history
