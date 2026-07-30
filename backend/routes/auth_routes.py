from flask import Blueprint, request
from controllers import auth_controller

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    return auth_controller.register(request.get_json(silent=True) or {})


@auth_bp.route("/login", methods=["POST"])
def login():
    return auth_controller.login(request.get_json(silent=True) or {})


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    return auth_controller.forgot_password(request.get_json(silent=True) or {})
