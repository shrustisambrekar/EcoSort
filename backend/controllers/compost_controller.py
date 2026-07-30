from models import compost_model, user_model
from services.points_service import award_points, POINTS, recalculate_streak, check_and_award_achievements
from utils.response import success, error
from utils.validators import require_fields, is_valid_date

# Simplified: a single fixed monthly goal for every user. A real deploy
# would likely make this user-configurable (e.g. a `goal_kg` column).
GOAL_KG_DEFAULT = 60


def add_entry(user_id, data):
    missing = require_fields(data, ["description", "quantity_kg", "entry_date"])
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", status_code=422)

    try:
        quantity_kg = float(data["quantity_kg"])
    except (TypeError, ValueError):
        return error("quantity_kg must be a number", status_code=422)
    if quantity_kg <= 0:
        return error("quantity_kg must be greater than 0", status_code=422)

    if not is_valid_date(data["entry_date"]):
        return error("entry_date must be a valid date in YYYY-MM-DD format", status_code=422)

    entry = compost_model.create_entry(
        user_id, data["description"], quantity_kg, data["entry_date"], data.get("classification_id")
    )
    award_points(user_id, POINTS["compost_entry"])
    recalculate_streak(user_id)
    check_and_award_achievements(user_id)
    return success(entry, "Compost entry added", 201)


def list_entries(user_id):
    entries = compost_model.list_for_user(user_id)
    total_kg = compost_model.total_kg_for_user(user_id)
    user = user_model.find_by_id(user_id)

    progress = {
        "currentKg": round(total_kg, 2),
        "goalKg": GOAL_KG_DEFAULT,
        "streakDays": (user or {}).get("streak_days", 0),
    }
    return success({"entries": entries, "progress": progress})


def update_entry(entry_id, user_id, data):
    fields = {k: data[k] for k in ("description", "quantity_kg", "entry_date") if k in data}
    if not fields:
        return error("No fields to update", status_code=422)

    if "quantity_kg" in fields:
        try:
            fields["quantity_kg"] = float(fields["quantity_kg"])
        except (TypeError, ValueError):
            return error("quantity_kg must be a number", status_code=422)
        if fields["quantity_kg"] <= 0:
            return error("quantity_kg must be greater than 0", status_code=422)

    if "entry_date" in fields and not is_valid_date(fields["entry_date"]):
        return error("entry_date must be a valid date in YYYY-MM-DD format", status_code=422)

    entry = compost_model.update_entry(entry_id, user_id, fields)
    if "entry_date" in fields or "quantity_kg" in fields:
        recalculate_streak(user_id)
    return success(entry, "Compost entry updated")


def delete_entry(entry_id, user_id):
    compost_model.delete_entry(entry_id, user_id)
    recalculate_streak(user_id)
    return success(None, "Compost entry deleted")
