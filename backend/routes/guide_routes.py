from flask import Blueprint, request
from controllers import guide_controller
from middleware.auth_middleware import admin_required

guide_bp = Blueprint("guide", __name__, url_prefix="/api/segregation-guide")


@guide_bp.route("", methods=["GET"])
def list_categories():
    # Reference data — left public/read-only for any visitor. Only
    # creating/editing categories requires an admin.
    return guide_controller.list_categories(request.args.get("search"), request.args.get("type"))


@guide_bp.route("", methods=["POST"])
@admin_required
def create_category():
    return guide_controller.create_category(request.get_json(silent=True) or {})


@guide_bp.route("/<category_id>", methods=["PUT"])
@admin_required
def update_category(category_id):
    return guide_controller.update_category(category_id, request.get_json(silent=True) or {})
