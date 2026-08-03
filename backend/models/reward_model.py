import datetime
from services.supabase_client import get_supabase

REWARDS_TABLE = "rewards"
REDEMPTIONS_TABLE = "reward_redemptions"


def list_rewards():
    sb = get_supabase()
    try:
        res = sb.table(REWARDS_TABLE).select("*").order("created_at", desc=True).execute()
        return res.data or []
    except Exception as e:
        print("Error fetching rewards:", e)
        return []


def create_reward(data):
    sb = get_supabase()
    payload = {
        "title": data.get("title"),
        "description": data.get("description", ""),
        "type": data.get("type", "coupon"),
        "points_required": int(data.get("points_required", 100)),
        "code": data.get("code", ""),
        "stock": int(data.get("stock", 100)),
        "status": data.get("status", "active"),
    }
    res = sb.table(REWARDS_TABLE).insert(payload).execute()
    return res.data[0] if res.data else None


def update_reward(reward_id, fields):
    sb = get_supabase()
    res = sb.table(REWARDS_TABLE).update(fields).eq("id", reward_id).execute()
    return res.data[0] if res.data else None


def delete_reward(reward_id):
    sb = get_supabase()
    sb.table(REWARDS_TABLE).delete().eq("id", reward_id).execute()


def list_redemptions():
    sb = get_supabase()
    try:
        res = (
            sb.table(REDEMPTIONS_TABLE)
            .select("*, users(name, email)")
            .order("created_at", desc=True)
            .execute()
        )
        return res.data or []
    except Exception as e:
        print("Error fetching redemptions:", e)
        return []


def update_redemption_status(redemption_id, status):
    sb = get_supabase()
    res = sb.table(REDEMPTIONS_TABLE).update({"status": status}).eq("id", redemption_id).execute()
    return res.data[0] if res.data else None


def stats():
    sb = get_supabase()
    rewards_issued = 0
    total_redeemed = 0
    try:
        res = sb.table(REDEMPTIONS_TABLE).select("points_spent, status").execute()
        rows = res.data or []
        rewards_issued = len([r for r in rows if r.get("status") == "approved"])
        total_redeemed = sum(r.get("points_spent", 0) for r in rows if r.get("status") == "approved")
    except Exception as e:
        print("Error calculating redemption stats:", e)

    return {
        "rewards_issued": rewards_issued,
        "total_redeemed_points": total_redeemed,
    }
