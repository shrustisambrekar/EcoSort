from flask import Blueprint, request
from controllers import compost_controller
from middleware.auth_middleware import token_required

compost_bp = Blueprint("compost", __name__, url_prefix="/api/compost")


@compost_bp.route("", methods=["GET"])
@token_required
def list_entries():
    return compost_controller.list_entries(request.user["user_id"])


@compost_bp.route("", methods=["POST"])
@token_required
def add_entry():
    return compost_controller.add_entry(request.user["user_id"], request.get_json(silent=True) or {})


@compost_bp.route("/<entry_id>", methods=["PUT"])
@token_required
def update_entry(entry_id):
    return compost_controller.update_entry(entry_id, request.user["user_id"], request.get_json(silent=True) or {})


@compost_bp.route("/<entry_id>", methods=["DELETE"])
@token_required
def delete_entry(entry_id):
    return compost_controller.delete_entry(entry_id, request.user["user_id"])
