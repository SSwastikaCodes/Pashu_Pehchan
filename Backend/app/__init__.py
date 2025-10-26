from flask import Flask
from .config import load_config_from_env
from .extensions import jwt, cors, limiter
from .services.db import init_db
from .routes.auth import auth_bp
from .routes.uploads import uploads_bp
from .routes.predict import predict_bp
from .routes.history import history_bp
from .routes.chat import chat_bp
from .routes.health import health_bp
from .services.model_service import load_model_on_startup


def create_app() -> Flask:
    app = Flask(__name__)
    load_config_from_env(app)

    # Extensions
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config.get("FRONTEND_ORIGINS_LIST", ["*"])}})
    limiter.init_app(app)

    # Database
    init_db(app)

    # Blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(uploads_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(history_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(health_bp, url_prefix="/api")

    # Model
    load_model_on_startup(app)

    return app
