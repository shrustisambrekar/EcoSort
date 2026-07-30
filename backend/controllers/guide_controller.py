from models import category_model
from utils.response import success, error


def list_categories(search=None, category_type=None):
    categories = category_model.list_categories()

    if category_type and category_type != "all":
        categories = [c for c in categories if c["type"] == category_type]

    if search:
        s = search.lower()
        categories = [
            c for c in categories
            if s in c["name"].lower() or any(s in ex.lower() for ex in (c.get("examples") or []))
        ]

    return success(categories)


def create_category(data):
    required = ["name", "type", "description", "instructions"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    category = category_model.create_category({
        "name": data["name"],
        "type": data["type"],
        "description": data["description"],
        "instructions": data["instructions"],
        "examples": data.get("examples", []),
    })
    return success(category, "Category created", 201)


def update_category(category_id, data):
    category = category_model.update_category(category_id, data)
    return success(category, "Category updated")
