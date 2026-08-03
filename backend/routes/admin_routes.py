from flask import Blueprint, request
from controllers import admin_controller
from middleware.auth_middleware import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/analytics", methods=["GET"])
@admin_required
def analytics():
    return admin_controller.get_analytics()


@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users():
    return admin_controller.list_users()


@admin_bp.route("/users/<user_id>", methods=["PATCH"])
@admin_required
def update_user_status(user_id):
    data = request.get_json(silent=True) or {}
    return admin_controller.update_user_status(user_id, data.get("status"))


@admin_bp.route("/education", methods=["GET"])
@admin_required
def list_articles():
    return admin_controller.list_articles_admin()


@admin_bp.route("/education", methods=["POST"])
@admin_required
def create_article():
    return admin_controller.create_article(request.get_json(silent=True) or {}, request.user["user_id"])


@admin_bp.route("/education/<article_id>", methods=["PUT"])
@admin_required
def update_article(article_id):
    return admin_controller.update_article(article_id, request.get_json(silent=True) or {})


@admin_bp.route("/education/<article_id>", methods=["DELETE"])
@admin_required
def delete_article(article_id):
    return admin_controller.delete_article(article_id)


@admin_bp.route("/categories", methods=["GET"])
@admin_required
def list_categories():
    return admin_controller.list_categories_admin()


@admin_bp.route("/categories", methods=["POST"])
@admin_required
def create_category():
    return admin_controller.create_category(request.get_json(silent=True) or {})


@admin_bp.route("/categories/<category_id>", methods=["PUT"])
@admin_required
def update_category(category_id):
    return admin_controller.update_category(category_id, request.get_json(silent=True) or {})
