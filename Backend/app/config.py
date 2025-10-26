import os
from datetime import timedelta


def _parse_origins(origins: str):
    return [o.strip() for o in origins.split(",") if o.strip()]


def load_config_from_env(app):
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev_secret")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev_jwt_secret")
    app.config["JWT_ALGORITHM"] = os.getenv("JWT_ALGORITHM", "HS256")
    expires = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "3600"))
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(seconds=expires)

    # Mongo
    app.config["MONGODB_URI"] = os.getenv("MONGODB_URI", "mongodb://localhost:27017/pashu_pechan")
    app.config["MONGODB_DB"] = os.getenv("MONGODB_DB", "pashu_pechan")

    # CORS
    origins = os.getenv("FRONTEND_ORIGINS", "*")
    app.config["FRONTEND_ORIGINS_LIST"] = _parse_origins(origins)

    # Rate limiting
    app.config["RATELIMIT_DEFAULT"] = os.getenv("RATELIMIT_DEFAULT", "200 per hour")

    # Auth lockout
    app.config["AUTH_MAX_LOGIN_ATTEMPTS"] = int(os.getenv("AUTH_MAX_LOGIN_ATTEMPTS", "5"))
    app.config["AUTH_LOCKOUT_MINUTES"] = int(os.getenv("AUTH_LOCKOUT_MINUTES", "15"))

    # Model
    app.config["MODEL_BASE_DIR"] = os.getenv("MODEL_BASE_DIR", os.path.join(os.path.dirname(__file__), "../../AI_Model"))
    app.config["MODEL_IMG_SIZE"] = tuple(int(x) for x in os.getenv("MODEL_IMG_SIZE", "224,224").split(","))

    # Chatbot
    app.config["CHATBOT_MODE"] = os.getenv("CHATBOT_MODE", "local")
    app.config["CHATBOT_SERVER_URL"] = os.getenv("CHATBOT_SERVER_URL", "http://localhost:5001")
