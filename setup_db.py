"""
setup_db.py
Run this ONCE to initialise the database:
  python setup_db.py

It will:
  1. Create the smart_parking_db database and tables (schema.sql)
  2. Create triggers (triggers.sql)
  3. Create views (views.sql)
  4. Insert sample data (sample_data.sql)
  5. Update the Users table with correct bcrypt password hashes

Default credentials after setup:
  admin     / admin123
  operator1 / operator123
  operator2 / operator123
"""

import os
import sys
import bcrypt
import pymysql

# ---- Edit these if your MariaDB settings differ ----
DB_HOST     = "localhost"
DB_PORT     = 3306
DB_USER     = "parking_app"
DB_PASSWORD = "12345"   # <-- set your MariaDB root password here
# ----------------------------------------------------

BASE = os.path.dirname(__file__)


def run_sql_file(conn, filepath):
    """Execute every statement in a .sql file, handling DELIMITER blocks."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    statements = []
    current    = []
    in_delim   = False

    for line in content.splitlines():
        stripped = line.strip()
        if stripped.upper().startswith("DELIMITER"):
            in_delim = not in_delim
            continue
        if in_delim:
            if stripped == "$$":
                stmt = "\n".join(current).strip()
                if stmt:
                    statements.append(stmt)
                current = []
            else:
                current.append(line)
        else:
            current.append(line)
            if stripped.endswith(";"):
                stmt = "\n".join(current).strip().rstrip(";").strip()
                if stmt and not stmt.startswith("--"):
                    statements.append(stmt)
                current = []

    with conn.cursor() as cursor:
        for stmt in statements:
            s = stmt.strip()
            if not s or s.startswith("--"):
                continue
            try:
                cursor.execute(s)
                conn.commit()
            except pymysql.err.OperationalError as e:
                code = e.args[0]
                # Ignore "already exists" type errors
                if code not in (1007, 1050, 1060, 1061, 1062, 1304):
                    print(f"  Warning [{code}]: {e.args[1]}")
            except pymysql.err.IntegrityError as e:
                # Ignore duplicate entries in sample data
                if e.args[0] != 1062:
                    print(f"  Warning: {e.args[1]}")


def main():
    print("Connecting to MariaDB…")
    try:
        conn = pymysql.connect(
            host     = DB_HOST,
            port     = DB_PORT,
            user     = DB_USER,
            password = DB_PASSWORD,
            charset  = "utf8mb4",
            autocommit = False,
            auth_plugin_map = {},
        )
    except pymysql.err.OperationalError as e:
        print(f"\nERROR: Cannot connect to MariaDB: {e}")
        print("\nMake sure MariaDB is running and DB_PASSWORD is correct in setup_db.py")
        sys.exit(1)

    sql_files = [
        os.path.join(BASE, "database", "schema.sql"),
        os.path.join(BASE, "database", "triggers.sql"),
        os.path.join(BASE, "database", "views.sql"),
    ]

    for f in sql_files:
        print(f"Running {os.path.basename(f)}…")
        run_sql_file(conn, f)

    # Switch to the new database before sample data
    with conn.cursor() as cur:
        cur.execute("USE smart_parking_db")
    conn.commit()

    print("Running sample_data.sql…")
    run_sql_file(conn, os.path.join(BASE, "database", "sample_data.sql"))

    # Update passwords with proper bcrypt hashes
    print("Setting password hashes…")
    users = [
        ("admin",     "admin123"),
        ("operator1", "operator123"),
        ("operator2", "operator123"),
    ]
    with conn.cursor() as cursor:
        for username, plain in users:
            hashed = bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()
            cursor.execute(
                "UPDATE smart_parking_db.Users SET password_hash = %s WHERE username = %s",
                (hashed, username)
            )
    conn.commit()
    conn.close()

    print("\nDatabase setup complete!")
    print("Run the app:  python app.py")
    print("Login:  admin / admin123   or   operator1 / operator123")


if __name__ == "__main__":
    main()
