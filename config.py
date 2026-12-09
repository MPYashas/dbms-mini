"""
Application configuration.
Edit DB_* values to match your MariaDB installation.
"""

import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "smart_parking_secret_key_change_in_prod")

    # --- MariaDB connection ---
    DB_HOST     = os.environ.get("DB_HOST",     "localhost")
    DB_PORT     = int(os.environ.get("DB_PORT", 3306))
    DB_USER     = os.environ.get("DB_USER",     "parking_app")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "12345")        # <-- set your MariaDB root password
    DB_NAME     = os.environ.get("DB_NAME",     "smart_parking_db")

    # Session lifetime (seconds)
    PERMANENT_SESSION_LIFETIME = 3600
