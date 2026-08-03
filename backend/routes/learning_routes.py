from flask import Blueprint, request
from controllers import learning_controller
from middleware.auth_middleware import token_required

learning_bp = Blueprint("learning", __name__, url_prefix="/api/education")


@learning_bp.route("", methods=["GET"])
@token_required
def list_articles():
    return learning_controller.list_articles(request.args.get("category"), request.args.get("search"))


@learning_bp.route("/<article_id>", methods=["GET"])
@token_required
def get_article(article_id):
    return learning_controller.get_article(article_id)

