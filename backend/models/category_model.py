from services.supabase_client import get_supabase

TABLE = "waste_categories"


def list_categories():
    sb = get_supabase()
    res = sb.table(TABLE).select("*").execute()
    return res.data or []


def find_by_type(category_type):
    sb = get_supabase()
    res = sb.table(TABLE).select("*").eq("type", category_type).limit(1).execute()
    return res.data[0] if res.data else None


def create_category(fields):
    sb = get_supabase()
    res = sb.table(TABLE).insert(fields).execute()
    return res.data[0] if res.data else None


def update_category(category_id, fields):
    sb = get_supabase()
    res = sb.table(TABLE).update(fields).eq("id", category_id).execute()
    return res.data[0] if res.data else None


def delete_category(category_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", category_id).execute()
