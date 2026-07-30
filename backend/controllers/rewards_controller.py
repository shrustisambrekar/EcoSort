from models import user_model, achievement_model
from utils.response import success

# Simplified: the next milestone is always the next multiple of 1000 points.
NEXT_MILESTONE_STEP = 1000


def get_rewards(user_id):
    user = user_model.find_by_id(user_id)
    points = (user or {}).get("eco_points", 0)
    next_milestone = ((points // NEXT_MILESTONE_STEP) + 1) * NEXT_MILESTONE_STEP

    all_achievements = achievement_model.list_achievements()
    earned_ids = {row["achievement_id"] for row in achievement_model.list_earned(user_id)}

    badges = [{
        "id": a["id"],
        "name": a["name"],
        "icon": a.get("icon", "star"),
        "earned": a["id"] in earned_ids,
    } for a in all_achievements]

    leaderboard_raw = user_model.get_leaderboard(limit=10)
    leaderboard = [{
        "rank": i + 1,
        "name": row["name"],
        "points": row.get("eco_points", 0),
        "me": row["id"] == user_id,
    } for i, row in enumerate(leaderboard_raw)]

    data = {
        "rewards": {"points": points, "nextRewardAt": next_milestone, "badges": badges},
        "leaderboard": leaderboard,
    }
    return success(data)
