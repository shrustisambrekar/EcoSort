from services.supabase_client import get_supabase

TABLE = "educational_content"


def list_articles(category=None, search=None):
    sb = get_supabase()
    query = sb.table(TABLE).select("*").eq("status", "published")
    if category and category != "all":
        query = query.eq("category", category)
    res = query.execute()
    articles = res.data or []

    if search:
        s = search.lower()
        articles = [
            a for a in articles
            if s in a["title"].lower() or s in (a.get("excerpt") or "").lower()
        ]
    return articles


def get_article(article_id):
    sb = get_supabase()
    res = sb.table(TABLE).select("*").eq("id", article_id).limit(1).execute()
    return res.data[0] if res.data else None


def list_all_admin():
    sb = get_supabase()
    res = sb.table(TABLE).select("*").order("created_at", desc=True).execute()
    return res.data or []


def find_by_title(title):
    sb = get_supabase()
    res = sb.table(TABLE).select("id").eq("title", title).limit(1).execute()
    return res.data[0] if res.data else None


def create_article(fields):
    sb = get_supabase()
    res = sb.table(TABLE).insert(fields).execute()
    return res.data[0] if res.data else None


def update_article(article_id, fields):
    sb = get_supabase()
    res = sb.table(TABLE).update(fields).eq("id", article_id).execute()
    return res.data[0] if res.data else None


def delete_article(article_id):
    sb = get_supabase()
    sb.table(TABLE).delete().eq("id", article_id).execute()
