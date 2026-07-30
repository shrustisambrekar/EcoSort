"""
Cross-cutting gamification logic: awarding eco-points, recalculating compost
streaks, and checking/unlocking achievements. Lives here (rather than inside
a single model) because it reads from multiple tables at once.
"""

import datetime
from models import user_model, classification_model, compost_model, achievement_model

# Points awarded per action. Tune freely — these are reasonable hackathon
# defaults, not a balanced economy.
POINTS = {
    "classification": 10,
    "compost_entry": 15,
    "article_complete": 20,
}


def award_points(user_id, amount):
    if amount <= 0:
        return None
    user = user_model.find_by_id(user_id)
    current = (user or {}).get("eco_points") or 0
    new_total = current + amount
    user_model.update_user(user_id, {"eco_points": new_total})
    return new_total


def _parse_date(value):
    if isinstance(value, datetime.date):
        return value
    return datetime.datetime.strptime(value, "%Y-%m-%d").date()


def recalculate_streak(user_id):
    """
    Counts consecutive days (ending today or yesterday — so a streak
    doesn't vanish just because today hasn't been logged yet) with at
    least one compost entry, and saves it on the user record.
    """
    entries = compost_model.list_for_user(user_id, limit=1000)
    unique_dates = sorted({_parse_date(e["entry_date"]) for e in entries}, reverse=True)

    if not unique_dates:
        streak = 0
    else:
        today = datetime.date.today()
        if unique_dates[0] not in (today, today - datetime.timedelta(days=1)):
            streak = 0
        else:
            streak = 1
            for i in range(1, len(unique_dates)):
                if (unique_dates[i - 1] - unique_dates[i]).days == 1:
                    streak += 1
                else:
                    break

    user_model.update_user(user_id, {"streak_days": streak})
    return streak


def check_and_award_achievements(user_id):
    """
    Checks the achievement criteria we can compute automatically
    (streak_days, classifications_count, compost_entries_count) and awards
    any newly-qualifying badges. Criteria types we can't compute yet
    (quiz_completions, leaderboard_rank — see database/schema.sql) are
    simply skipped until those features exist; they won't error, they just
    won't auto-award.

    Returns the list of newly-earned achievement rows.
    """
    user = user_model.find_by_id(user_id)
    stats = {
        "streak_days": (user or {}).get("streak_days") or 0,
        "classifications_count": classification_model.count_for_user(user_id),
        "compost_entries_count": compost_model.count_for_user(user_id),
    }

    all_achievements = achievement_model.list_achievements()
    earned_ids = {row["achievement_id"] for row in achievement_model.list_earned(user_id)}

    newly_earned = []
    for ach in all_achievements:
        if ach["id"] in earned_ids:
            continue
        criteria = ach.get("criteria") or {}
        c_type, c_value = criteria.get("type"), criteria.get("value")
        if c_type in stats and c_value is not None and stats[c_type] >= c_value:
            achievement_model.award_to_user(user_id, ach["id"])
            award_points(user_id, ach.get("points_value") or 0)
            newly_earned.append(ach)

    return newly_earned
