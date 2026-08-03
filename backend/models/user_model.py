import datetime
from services.supabase_client import get_supabase

TABLE = "users"


def create_user(name, email, password_hash, role="user"):
    sb = get_supabase()
    res = sb.table(TABLE).insert({
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "role": role,
    }).execute()
    return res.data[0] if res.data else None


def find_by_email(email):
    sb = get_supabase()
    res = sb.table(TABLE).select("*").eq("email", email).limit(1).execute()
    return res.data[0] if res.data else None


def find_by_id(user_id):
    sb = get_supabase()
    res = sb.table(TABLE).select("*").eq("id", user_id).limit(1).execute()
    return res.data[0] if res.data else None


def find_by_username(username):
    sb = get_supabase()
    res = sb.table(TABLE).select("*").eq("username", username).limit(1).execute()
    return res.data[0] if res.data else None


def update_user(user_id, fields):
    sb = get_supabase()
    res = sb.table(TABLE).update(fields).eq("id", user_id).execute()
    return res.data[0] if res.data else None



def update_last_login(user_id):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return update_user(user_id, {"last_login_at": now})


def set_status(user_id, status):
    return update_user(user_id, {"status": status})


def list_users(limit=200, offset=0):
    sb = get_supabase()
    res = (
        sb.table(TABLE)
        .select("*")
        .order("created_at", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )
    return res.data or []


def get_leaderboard(limit=10):
    sb = get_supabase()
    res = (
        sb.table(TABLE)
        .select("id,name,eco_points")
        .order("eco_points", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


def count_all():
    """Total registered users — uses Supabase's count=exact instead of
    fetching every row just to call len() on it (Phase 5 perf fix)."""
    sb = get_supabase()
    res = sb.table(TABLE).select("id", count="exact").execute()
    return res.count or 0


def monthly_growth(months=6):
    """
    Returns (labels, cumulative_counts) — total registered users at the
    end of each of the last N calendar months, oldest first. Used for the
    admin analytics "user growth" chart.
    """
    sb = get_supabase()
    res = sb.table(TABLE).select("created_at").execute()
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

    counts = []
    for start in month_starts:
        next_start = (
            datetime.date(start.year + 1, 1, 1)
            if start.month == 12
            else datetime.date(start.year, start.month + 1, 1)
        )
        cumulative = 0
        for row in rows:
            created = datetime.datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")).date()
            if created < next_start:
                cumulative += 1
        counts.append(cumulative)

    labels = [d.strftime("%b") for d in month_starts]
    return labels, counts


def delete_user(user_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", user_id).execute()


def count_active_today():
    sb = get_supabase()
    today_start = datetime.date.today().isoformat()
    try:
        res = sb.table(TABLE).select("id", count="exact").gte("last_login_at", today_start).execute()
        return res.count or 0
    except Exception:
        return 0


def count_new_this_week():
    sb = get_supabase()
    week_ago = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    try:
        res = sb.table(TABLE).select("id", count="exact").gte("created_at", week_ago).execute()
        return res.count or 0
    except Exception:
        return 0


def total_points_all():
    sb = get_supabase()
    try:
        res = sb.table(TABLE).select("eco_points").execute()
        return sum((row.get("eco_points") or 0) for row in (res.data or []))
    except Exception:
        return 0

