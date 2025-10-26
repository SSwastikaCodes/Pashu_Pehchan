from datetime import datetime, timedelta
from passlib.context import CryptContext
from flask import current_app

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Simple in-memory lockout tracker; replace with DB-based if needed
_failed_logins = {}
_locked_until = {}


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


def is_locked(username_or_email: str) -> bool:
    until = _locked_until.get(username_or_email)
    if until and until > datetime.utcnow():
        return True
    return False


def register_failed_login(username_or_email: str):
    conf_max = current_app.config.get("AUTH_MAX_LOGIN_ATTEMPTS", 5)
    conf_minutes = current_app.config.get("AUTH_LOCKOUT_MINUTES", 15)
    _failed_logins[username_or_email] = _failed_logins.get(username_or_email, 0) + 1
    if _failed_logins[username_or_email] >= conf_max:
        _locked_until[username_or_email] = datetime.utcnow() + timedelta(minutes=conf_minutes)
        _failed_logins[username_or_email] = 0


def reset_failed_login(username_or_email: str):
    _failed_logins.pop(username_or_email, None)
    _locked_until.pop(username_or_email, None)
