from models import user_model, classification_model, compost_model, category_model, article_model
from utils.response import success, error


def get_analytics():
    total_users = user_model.count_all()
    total_classifications = classification_model.count_all()
    total_compost_kg = compost_model.total_kg_all()
    top_category = classification_model.top_category_all()
    monthly_labels, monthly_growth = user_model.monthly_growth()

    data = {
        "totalUsers": total_users,
        "totalClassifications": total_classifications,
        "totalCompostKg": round(total_compost_kg, 1),
        "topCategory": (top_category or "compostable").title(),
        "monthlyLabels": monthly_labels,
        "monthlyGrowth": monthly_growth,
    }
    return success(data)


def list_users():
    users = user_model.list_users()
    shaped = [{
        "id": u["id"],
        "name": u["name"],
        "email": u["email"],
        "joined": u.get("created_at"),
        "points": u.get("eco_points", 0),
        "status": u.get("status", "active"),
    } for u in users]
    return success(shaped)


def update_user_status(user_id, status):
    if status not in ("active", "suspended"):
        return error("status must be 'active' or 'suspended'", status_code=422)
    user_model.set_status(user_id, status)
    return success(None, "User status updated")


def list_articles_admin():
    return success(article_model.list_all_admin())


def create_article(data, admin_id):
    required = ["title", "category"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    article = article_model.create_article({
        "title": data["title"],
        "body": data.get("body", ""),
        "category": data["category"],
        "minutes": data.get("minutes", 3),
        "excerpt": data.get("excerpt", ""),
        "status": data.get("status", "draft"),
        "created_by": admin_id,
    })
    return success(article, "Article created", 201)


def update_article(article_id, data):
    article = article_model.update_article(article_id, data)
    return success(article, "Article updated")


def delete_article(article_id):
    article_model.delete_article(article_id)
    return success(None, "Article deleted")


def list_categories_admin():
    return success(category_model.list_categories())
