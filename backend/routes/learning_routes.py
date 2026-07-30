from flask import Blueprint, request
from controllers import learning_controller

learning_bp = Blueprint("learning", __name__, url_prefix="/api/education")


@learning_bp.route("", methods=["GET"])
def list_articles():
    return learning_controller.list_articles(request.args.get("category"), request.args.get("search"))


@learning_bp.route("/<article_id>", methods=["GET"])
def get_article(article_id):
    return learning_controller.get_article(article_id)
