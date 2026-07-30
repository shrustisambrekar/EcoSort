from models import article_model
from utils.response import success, error


def list_articles(category=None, search=None):
    articles = article_model.list_articles(category, search)
    shaped = [{
        "id": a["id"],
        "title": a["title"],
        "category": a["category"],
        "minutes": a.get("minutes", 3),
        "excerpt": a.get("excerpt", ""),
    } for a in articles]
    return success(shaped)


def get_article(article_id):
    article = article_model.get_article(article_id)
    if not article:
        return error("Article not found", status_code=404)
    return success(article)
