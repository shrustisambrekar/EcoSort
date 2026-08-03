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

    if article_model.find_by_title(data["title"]):
        return error("An article with this title already exists", status_code=409)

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
    if data.get("title"):
        existing = article_model.find_by_title(data["title"])
        if existing and str(existing["id"]) != str(article_id):
            return error("An article with this title already exists", status_code=409)

    article = article_model.update_article(article_id, data)
    if not article:
        return error("Article not found", status_code=404)
    return success(article, "Article updated")


def delete_article(article_id):
    article_model.delete_article(article_id)
    return success(None, "Article deleted")


def list_categories_admin():
    return success(category_model.list_categories())


# The four category types are a fixed, closed set — enforced by a DB check
# constraint (schema.sql) and relied on everywhere else in the app (chip
# colors, the AI classifier's category mapping, the dashboard's waste
# breakdown chart). So "type" can be set on create but is never editable
# afterwards, and there is no delete: removing one of the four would leave
# those other features with a category they can no longer look up.
VALID_CATEGORY_TYPES = ("compostable", "recyclable", "landfill", "hazardous")


def create_category(data):
    required = ["name", "type", "description", "instructions"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    category_type = data["type"]
    if category_type not in VALID_CATEGORY_TYPES:
        return error(f"type must be one of: {', '.join(VALID_CATEGORY_TYPES)}", status_code=422)

    examples = data.get("examples", [])
    if not isinstance(examples, list):
        return error("examples must be a list of strings", status_code=422)

    if category_model.find_by_type(category_type):
        return error(f"A category with type '{category_type}' already exists", status_code=409)

    category = category_model.create_category({
        "name": data["name"],
        "type": category_type,
        "description": data["description"],
        "instructions": data["instructions"],
        "examples": examples,
    })
    return success(category, "Category created", 201)


def update_category(category_id, data):
    fields = {
        k: v for k, v in data.items()
        if k in ("name", "description", "instructions", "examples") and v is not None
    }
    if not fields:
        return error("No editable fields provided", status_code=422)
    if "examples" in fields and not isinstance(fields["examples"], list):
        return error("examples must be a list of strings", status_code=422)

    category = category_model.update_category(category_id, fields)
    if not category:
        return error("Category not found", status_code=404)
    return success(category, "Category updated")
