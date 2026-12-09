"""
Smart Parking Management System - Application Entry Point
"""

from flask import Flask, redirect, url_for
from config import Config

# --- Blueprint imports ---
from routes.auth         import auth_bp
from routes.owners       import owners_bp
from routes.vehicles     import vehicles_bp
from routes.parking_lots import parking_lots_bp
from routes.parking_slots import parking_slots_bp
from routes.parking      import parking_bp
from routes.payments     import payments_bp
from routes.reports      import reports_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Register DB teardown
    from services import db as db_module
    db_module.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(owners_bp,       url_prefix="/owners")
    app.register_blueprint(vehicles_bp,     url_prefix="/vehicles")
    app.register_blueprint(parking_lots_bp, url_prefix="/lots")
    app.register_blueprint(parking_slots_bp,url_prefix="/slots")
    app.register_blueprint(parking_bp,      url_prefix="/parking")
    app.register_blueprint(payments_bp,     url_prefix="/payments")
    app.register_blueprint(reports_bp,      url_prefix="/reports")

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
