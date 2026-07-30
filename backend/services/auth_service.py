"""
Password hashing (via Werkzeug — already a Flask dependency, no extra
package needed) and JWT issuing. Verification lives in
middleware/auth_middleware.py since it's used as a request gate, not a
one-off service call.
"""

import datetime
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)


def generate_token(user_id, email, role):
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "iat": now,
        "exp": now + datetime.timedelta(hours=Config.JWT_EXP_HOURS),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm="HS256")
