import datetime
from services.supabase_client import get_supabase

TABLE = "waste_classifications"


def create_classification(
    user_id, image_url, category_type, confidence,
    detailed_category=None, biodegradable=None, compostable=None,
    estimated_compost_time=None, disposal_instruction=None, image_filename=None,
):
    """
    The last six params are new in Phase 4 (AI integration) — all optional,
    defaulting to None/NULL, so Phase 3 call sites that only pass the
    first four arguments are unaffected.
    """
    sb = get_supabase()
    payload = {
        "user_id": user_id,
        "image_url": image_url,
        "predicted_category": category_type,
        "confidence": confidence,
    }
    extra = {
        "detailed_category": detailed_category,
        "biodegradable": biodegradable,
        "compostable": compostable,
        "estimated_compost_time": estimated_compost_time,
        "disposal_instruction": disposal_instruction,
        "image_filename": image_filename,
    }
    payload.update({k: v for k, v in extra.items() if v is not None})

    res = sb.table(TABLE).insert(payload).execute()
    return res.data[0] if res.data else None


def list_for_user(user_id, limit=50):
    sb = get_supabase()
    res = (
        sb.table(TABLE)
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


def delete_classification(classification_id, user_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", classification_id).eq("user_id", user_id).execute()


def count_for_user(user_id):
    sb = get_supabase()
    res = sb.table(TABLE).select("id", count="exact").eq("user_id", user_id).execute()
    return res.count or 0


def get_user_activity_summary(user_id, limit=1000):
    """
    Single query backing both the dashboard's category-breakdown chart and
    its weekly-activity chart — previously two separate model calls each
    re-fetched the same rows independently (Phase 5 perf fix).
    Returns (category_counts: dict, weekly_labels: list, weekly_values: list).
    """
    sb = get_supabase()
    res = (
        sb.table(TABLE)
        .select("predicted_category, created_at")
        .eq("user_id", user_id)
        .limit(limit)
        .execute()
    )
    rows = res.data or []

    category_counts = {}
    for row in rows:
        cat = row["predicted_category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    today = datetime.date.today()
    days = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]
    day_counts = {d: 0 for d in days}
    for row in rows:
        ts = row["created_at"].replace("Z", "+00:00")
        d = datetime.datetime.fromisoformat(ts).date()
        if d in day_counts:
            day_counts[d] += 1

    weekly_labels = [d.strftime("%a") for d in days]
    weekly_values = [day_counts[d] for d in days]
    return category_counts, weekly_labels, weekly_values


def count_all():
    sb = get_supabase()
    res = sb.table(TABLE).select("id", count="exact").execute()
    return res.count or 0


def top_category_all():
    sb = get_supabase()
    res = sb.table(TABLE).select("predicted_category").execute()
    counts = {}
    for row in res.data or []:
        cat = row["predicted_category"]
        counts[cat] = counts.get(cat, 0) + 1
    if not counts:
        return None
    return max(counts, key=counts.get)
