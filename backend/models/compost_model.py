import datetime
from services.supabase_client import get_supabase

TABLE = "compost_entries"


def create_entry(user_id, description, quantity_kg, entry_date, classification_id=None):
    sb = get_supabase()
    res = sb.table(TABLE).insert({
        "user_id": user_id,
        "description": description,
        "quantity_kg": quantity_kg,
        "entry_date": entry_date,
        "classification_id": classification_id,
    }).execute()
    return res.data[0] if res.data else None


def list_for_user(user_id, limit=100):
    sb = get_supabase()
    res = (
        sb.table(TABLE)
        .select("*")
        .eq("user_id", user_id)
        .order("entry_date", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


def update_entry(entry_id, user_id, fields):
    sb = get_supabase()
    res = sb.table(TABLE).update(fields).eq("id", entry_id).eq("user_id", user_id).execute()
    return res.data[0] if res.data else None


def delete_entry(entry_id, user_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", entry_id).eq("user_id", user_id).execute()


def count_for_user(user_id):
    sb = get_supabase()
    res = sb.table(TABLE).select("id", count="exact").eq("user_id", user_id).execute()
    return res.count or 0


def total_kg_for_user(user_id):
    sb = get_supabase()
    res = sb.table(TABLE).select("quantity_kg").eq("user_id", user_id).execute()
    return sum((row.get("quantity_kg") or 0) for row in (res.data or []))


def count_this_week_for_user(user_id):
    """
    Entries logged in the last 7 days (today inclusive) — backs the
    dashboard's "+N this week" delta under the Compost Entries stat card.
    Mirrors the day-window used by classification_model.get_user_activity_summary.
    """
    sb = get_supabase()
    cutoff = (datetime.date.today() - datetime.timedelta(days=6)).isoformat()
    res = (
        sb.table(TABLE)
        .select("id", count="exact")
        .eq("user_id", user_id)
        .gte("entry_date", cutoff)
        .execute()
    )
    return res.count or 0


def total_kg_all():
    sb = get_supabase()
    res = sb.table(TABLE).select("quantity_kg").execute()
    return sum((row.get("quantity_kg") or 0) for row in (res.data or []))


def count_all():
    sb = get_supabase()
    res = sb.table(TABLE).select("id", count="exact").execute()
    return res.count or 0


def avg_kg_all():
    sb = get_supabase()
    res = sb.table(TABLE).select("quantity_kg").execute()
    rows = res.data or []
    if not rows:
        return 0.0
    total = sum((row.get("quantity_kg") or 0) for row in rows)
    return round(total / len(rows), 2)


def list_all_admin(limit=200):
    sb = get_supabase()
    try:
        res = (
            sb.table(TABLE)
            .select("*, users(name, email)")
            .order("entry_date", desc=True)
            .limit(limit)
            .execute()
        )
        return res.data or []
    except Exception as e:
        print("Error listing compost entries admin:", e)
        res = sb.table(TABLE).select("*").order("entry_date", desc=True).limit(limit).execute()
        return res.data or []


def update_entry_admin(entry_id, fields):
    sb = get_supabase()
    res = sb.table(TABLE).update(fields).eq("id", entry_id).execute()
    return res.data[0] if res.data else None


def delete_entry_admin(entry_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", entry_id).execute()


def get_top_contributors(limit=5):
    sb = get_supabase()
    try:
        res = sb.table(TABLE).select("quantity_kg, users(id, name, email)").execute()
        rows = res.data or []
        user_totals = {}
        for r in rows:
            u = r.get("users") or {}
            uid = u.get("id") or "unknown"
            uname = u.get("name") or "Anonymous User"
            kg = float(r.get("quantity_kg") or 0)
            if uid not in user_totals:
                user_totals[uid] = {"name": uname, "total_kg": 0.0, "entries": 0}
            user_totals[uid]["total_kg"] += kg
            user_totals[uid]["entries"] += 1
        
        sorted_users = sorted(user_totals.values(), key=lambda x: x["total_kg"], reverse=True)
        return sorted_users[:limit]
    except Exception as e:
        print("Error getting top contributors:", e)
        return []


def get_monthly_trends(months=6):
    sb = get_supabase()
    res = sb.table(TABLE).select("quantity_kg, entry_date").execute()
    rows = res.data or []

    today = datetime.date.today()
    month_starts = []
    year, month = today.year, today.month
    for _ in range(months):
        month_starts.append(datetime.date(year, month, 1))
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    month_starts.reverse()

    monthly_kgs = []
    for start in month_starts:
        next_start = (
            datetime.date(start.year + 1, 1, 1)
            if start.month == 12
            else datetime.date(start.year, start.month + 1, 1)
        )
        total = 0.0
        for row in rows:
            ed = row.get("entry_date")
            if ed:
                if isinstance(ed, str):
                    d = datetime.datetime.fromisoformat(ed.split("T")[0]).date()
                else:
                    d = ed
                if start <= d < next_start:
                    total += float(row.get("quantity_kg") or 0)
        monthly_kgs.append(round(total, 1))

    labels = [d.strftime("%b") for d in month_starts]
    return labels, monthly_kgs

