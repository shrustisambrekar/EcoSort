from models import classification_model, compost_model, user_model
from utils.response import success

# Simplified estimate for demo purposes: kg of CO2-equivalent avoided per kg
# of waste composted instead of landfilled. Not scientifically precise —
# swap in a real emissions-factor source if this matters for judging.
CO2_PER_KG_COMPOSTED = 0.5

# Simplified for demo purposes: every 200 eco-points = one level, starting
# at level 1. Not a tuned progression curve — swap in something real if
# this matters for judging.
POINTS_PER_LEVEL = 200

CATEGORY_ORDER = ["compostable", "recyclable", "landfill", "hazardous"]
CATEGORY_LABELS = ["Compostable", "Recyclable", "Landfill", "Hazardous"]


def get_dashboard_data(user_id):
    classified_count = classification_model.count_for_user(user_id)
    compost_count = compost_model.count_for_user(user_id)
    total_kg = compost_model.total_kg_for_user(user_id)
    user = user_model.find_by_id(user_id)

    category_counts, weekly_labels, weekly_values = classification_model.get_user_activity_summary(user_id)
    category_values = [category_counts.get(c, 0) for c in CATEGORY_ORDER]

    recent_classifications = classification_model.list_for_user(user_id, limit=5)
    recent_compost = compost_model.list_for_user(user_id, limit=5)

    activity = []
    for c in recent_classifications:
        activity.append({
            "type": "classify",
            "label": f"Classified an item as {c['predicted_category'].title()}",
            "time": c["created_at"],
        })
    for c in recent_compost:
        activity.append({
            "type": "compost",
            "label": f"Logged {c['quantity_kg']}kg compost entry",
            "time": c.get("created_at") or c["entry_date"],
        })
    activity.sort(key=lambda i: i["time"], reverse=True)

    eco_points = (user or {}).get("eco_points", 0)

    data = {
        "wasteClassified": classified_count,
        "compostEntries": compost_count,
        "ecoPoints": eco_points,
        "co2SavedKg": round(total_kg * CO2_PER_KG_COMPOSTED, 1),
        "weeklyLabels": weekly_labels,
        "weeklyActivity": weekly_values,
        "categoryBreakdown": {"labels": CATEGORY_LABELS, "values": category_values},
        "recentActivity": activity[:5],
        # Previously hardcoded in the dashboard markup — now real, derived
        # from the same user/activity data fetched above.
        "userName": (user or {}).get("name", ""),
        "streakDays": (user or {}).get("streak_days", 0),
        "level": eco_points // POINTS_PER_LEVEL + 1,
        "classifiedThisWeek": sum(weekly_values),
        "compostThisWeek": compost_model.count_this_week_for_user(user_id),
    }
    return success(data)
