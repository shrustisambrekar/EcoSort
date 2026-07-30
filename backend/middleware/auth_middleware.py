"""
@token_required — any logged-in user.
@optional_token_required — logged-in user if token provided, otherwise request.user = None.
@admin_required — logged-in AND role == 'admin'.

Attaches the decoded payload to `request.user` as
{ user_id, email, role, iat, exp } for the view function to read.
"""

from functools import wraps
import jwt
from flask import request
from config import Config
from utils.response import error


def _get_token_from_header():
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1].strip()
    return None


def _authenticate():
    """Returns (payload, None) on success or (None, error_response) on failure."""
    token = _get_token_from_header()
    if not token:
        return None, error("Authentication token is missing", status_code=401)
    try:
        payload = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None, error("Session expired, please log in again", status_code=401)
    except jwt.InvalidTokenError:
        return None, error("Invalid authentication token", status_code=401)
    return payload, None


def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        payload, err = _authenticate()
        if err:
            return err
        request.user = payload
        return f(*args, **kwargs)
    return wrapper


def optional_token_required(f):
    """Extracts user token if present, otherwise sets request.user = None without rejecting."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = _get_token_from_header()
        if token:
            try:
                payload = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
                request.user = payload
            except Exception:
                request.user = None
        else:
            request.user = None
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        payload, err = _authenticate()
        if err:
            return err
        if payload.get("role") != "admin":
            return error("Admin access required", status_code=403)
        request.user = payload
        return f(*args, **kwargs)
    return wrapper
