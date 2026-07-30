from flask import Blueprint, request
from controllers import dashboard_controller
from middleware.auth_middleware import token_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/stats", methods=["GET"])
@token_required
def stats():
    return dashboard_controller.get_dashboard_data(request.user["user_id"])
