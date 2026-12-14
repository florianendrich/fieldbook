"""Authentication: credential checks, password hashing, login rate limiting."""

import time
from threading import Lock

from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash

from database.models.user import User
from service.errors import ValidationError

MIN_PASSWORD_LENGTH = 10
MAX_ATTEMPTS = 5
LOCKOUT_WINDOW_SECONDS = 15 * 60

_attempts: dict[str, list[float]] = {}
_lock = Lock()


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _prune(attempts: list[float], now: float) -> list[float]:
    return [t for t in attempts if now - t < LOCKOUT_WINDOW_SECONDS]


def is_locked_out(email: str) -> bool:
    email = _normalize_email(email)
    with _lock:
        return len(_prune(_attempts.get(email, []), time.time())) >= MAX_ATTEMPTS


def record_failure(email: str) -> None:
    email = _normalize_email(email)
    with _lock:
        attempts = _prune(_attempts.get(email, []), time.time())
        attempts.append(time.time())
        _attempts[email] = attempts


def clear_attempts(email: str) -> None:
    email = _normalize_email(email)
    with _lock:
        _attempts.pop(email, None)


def reset_attempts() -> None:
    with _lock:
        _attempts.clear()


def validate_password(password: str) -> str | None:
    """Return an error message if the password is too weak, otherwise None."""
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Das Passwort muss mindestens {MIN_PASSWORD_LENGTH} Zeichen lang sein."
    return None


def authenticate(session, email: str, password: str):
    """Return the user if email+password are valid, otherwise None."""
    email = _normalize_email(email)
    user = session.scalars(select(User).where(User.email == email)).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return None
    return user


def create_user(session, email: str, password: str):
    """Create a user, or reset its password if the email already exists."""
    email = _normalize_email(email)
    error = validate_password(password)
    if error:
        raise ValidationError(message=error)

    user = session.scalars(select(User).where(User.email == email)).first()
    if user is None:
        user = User(email=email, password_hash=generate_password_hash(password))
        session.add(user)
    else:
        user.password_hash = generate_password_hash(password)
    session.commit()
    return user
