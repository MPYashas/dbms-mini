from flask import Flask

def create_app():
    app = Flask(__name__)

    from routes.auth import auth_bp
    from routes.owners import owners_bp
    from routes.vehicles import vehicles_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(owners_bp)
    app.register_blueprint(vehicles_bp)

    return app

if __name__ == "__main__":
    create_app().run(debug=True)