from flask import Blueprint, request
from controllers import rewards_controller
from middleware.auth_middleware import token_required

rewards_bp = Blueprint("rewards", __name__, url_prefix="/api/rewards")


@rewards_bp.route("", methods=["GET"])
@token_required
def get_rewards():
    return rewards_controller.get_rewards(request.user["user_id"])
