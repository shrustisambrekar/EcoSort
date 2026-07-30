from services.supabase_client import get_supabase


def list_achievements():
    sb = get_supabase()
    res = sb.table("achievements").select("*").execute()
    return res.data or []


def list_earned(user_id):
    sb = get_supabase()
    res = (
        sb.table("user_achievements")
        .select("achievement_id, earned_at")
        .eq("user_id", user_id)
        .execute()
    )
    return res.data or []


def award_to_user(user_id, achievement_id):
    sb = get_supabase()
    sb.table("user_achievements").insert({
        "user_id": user_id,
        "achievement_id": achievement_id,
    }).execute()
