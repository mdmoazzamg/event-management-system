from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from datetime import timedelta

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    # JWT Config
    app.config["JWT_SECRET_KEY"] = "super-secret-key"
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=5)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Import models (inside app context)
    from app.models import User
    from app.models.event import Event
    from app.models.token_blocklist import TokenBlocklist

    # JWT Blocklist Check
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        token = TokenBlocklist.query.filter_by(jti=jti).first()
        return token is not None

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.event import event_bp
    from app.routes.booking import booking_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(event_bp)
    app.register_blueprint(booking_bp)

    @app.route("/")
    def home():
        return "EMS Server Running 🚀"

    return app