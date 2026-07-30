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
