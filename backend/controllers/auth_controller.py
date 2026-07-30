from models import user_model
from services.auth_service import hash_password, verify_password, generate_token
from utils.validators import is_valid_email, is_valid_password, require_fields
from utils.response import success, error


def register(data):
    missing = require_fields(data, ["name", "email", "password"])
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    name = data["name"].strip()
    email = data["email"].strip().lower()
    password = data["password"]

    if not is_valid_email(email):
        return error("Enter a valid email address", status_code=422)
    if not is_valid_password(password):
        return error("Password must be at least 6 characters", status_code=422)
    if user_model.find_by_email(email):
        return error("An account with this email already exists", status_code=409)

    user = user_model.create_user(name, email, hash_password(password))
    if not user:
        return error("Could not create your account, please try again")

    token = generate_token(user["id"], user["email"], user.get("role", "user"))
    return success({"token": token, "user": _public_user(user)}, "Account created successfully", 201)


def login(data):
    missing = require_fields(data, ["email", "password"])
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    email = data["email"].strip().lower()
    password = data["password"]

    user = user_model.find_by_email(email)
    if not user or not verify_password(password, user["password_hash"]):
        return error("Invalid email or password", status_code=401)
    if user.get("status") == "suspended":
        return error("This account has been suspended", status_code=403)

    user_model.update_last_login(user["id"])
    token = generate_token(user["id"], user["email"], user.get("role", "user"))
    return success({"token": token, "user": _public_user(user)}, "Logged in successfully")


def forgot_password(data):
    missing = require_fields(data, ["email"])
    if missing:
        return error("Email is required", status_code=422)

    # Simplified demo implementation — a real deploy would generate a signed
    # reset token and email it. We intentionally return the same message
    # whether or not the email exists, to avoid leaking which emails are
    # registered (account enumeration).
    return success(None, "If an account exists for that email, a reset link has been sent")


def _public_user(user):
    """Shape returned to the frontend — never includes password_hash."""
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user.get("role", "user"),
        "ecoPoints": user.get("eco_points", 0),
        "streakDays": user.get("streak_days", 0),
        "location": user.get("location"),
        "joined": user.get("created_at"),
    }
