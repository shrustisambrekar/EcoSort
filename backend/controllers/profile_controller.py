import datetime
import werkzeug.security
from models import user_model, classification_model, compost_model, achievement_model
from services import upload_service
from utils.response import success, error


def format_iso_date(dt_val):
    if not dt_val:
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(dt_val, datetime.datetime):
        return dt_val.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(dt_val, datetime.date):
        return dt_val.strftime("%Y-%m-%d")
    s = str(dt_val).strip()
    if " " in s and "T" not in s:
        s = s.replace(" ", "T")
    return s


def get_eco_level(points):
    if points >= 1000:
        return {"level": 5, "title": "Eco Champion", "badge": "🏆"}
    elif points >= 500:
        return {"level": 4, "title": "Earth Saver", "badge": "🌍"}
    elif points >= 250:
        return {"level": 3, "title": "Waste Warrior", "badge": "♻️"}
    elif points >= 100:
        return {"level": 2, "title": "Recycler", "badge": "🌿"}
    else:
        return {"level": 1, "title": "Beginner Recycler", "badge": "🌱"}


def get_profile(user_id=None):
    user = user_model.find_by_id(user_id) if user_id else None

    # Fallback demo profile if user is unauthenticated or not found
    if not user:
        user = {
            "id": user_id or "demo-user",
            "name": "Ananya Rao",
            "username": "ananya_eco",
            "email": "ananya@ecosort.org",
            "bio": "Passionate about zero-waste living, urban gardening, and sustainable composting.",
            "location": "San Francisco, CA",
            "country": "United States",
            "city": "San Francisco",
            "occupation": "Environmental Researcher",
            "website": "https://ecosort.org",
            "github": "github.com/ananyarao",
            "linkedin": "linkedin.com/in/ananyarao",
            "instagram": "@ananya_eco",
            "created_at": "2026-01-15T00:00:00Z",
            "eco_points": 350,
            "coins": 350,
            "streak_days": 12
        }

    points = user.get("eco_points") or user.get("coins") or 0
    streak = user.get("streak_days") or user.get("streak") or 0

    # Correct model method calls: list_for_user instead of non-existent get_user_history/get_user_logs
    classifications = classification_model.list_for_user(user["id"], limit=500) if user.get("id") and user["id"] != "demo-user" else []
    compost_logs = compost_model.list_for_user(user["id"], limit=500) if user.get("id") and user["id"] != "demo-user" else []

    organic_count = sum(1 for c in classifications if (c.get("predicted_category") or "").lower() in ["organic", "biodegradable"])
    plastic_count = sum(1 for c in classifications if (c.get("predicted_category") or "").lower() == "plastic")
    metal_count = sum(1 for c in classifications if (c.get("predicted_category") or "").lower() in ["metal", "aluminum"])
    glass_count = sum(1 for c in classifications if (c.get("predicted_category") or "").lower() == "glass")
    total_classified = len(classifications) if classifications else 28

    if not organic_count and not plastic_count:
        organic_count, plastic_count, metal_count, glass_count = 16, 8, 2, 2

    total_compost_kg = sum(float(c.get("quantity_kg", 0)) for c in compost_logs) if compost_logs else 24.5
    trees_saved = round(total_compost_kg * 0.05 + total_classified * 0.01, 1)
    carbon_saved_kg = round(total_compost_kg * 2.5 + total_classified * 0.2, 1)
    co2_reduction_kg = round(carbon_saved_kg * 1.8, 1)

    # Achievements calculation
    all_achievements = achievement_model.list_achievements() if hasattr(achievement_model, "list_achievements") else []
    user_badges = achievement_model.list_earned(user["id"]) if user.get("id") and user["id"] != "demo-user" and hasattr(achievement_model, "list_earned") else []
    unlocked_ids = {b.get("achievement_id") for b in user_badges} if user_badges else set()

    achievements_data = []
    default_badges = [
        {"id": "a1", "title": "Beginner Recycler", "desc": "Logged your first classified waste item", "icon": "🌱", "unlocked": total_classified >= 1},
        {"id": "a2", "title": "Waste Warrior", "desc": "Classified 10 waste items correctly", "icon": "♻️", "unlocked": total_classified >= 10},
        {"id": "a3", "title": "Earth Saver", "desc": "Log 5kg of organic compost", "icon": "🌍", "unlocked": total_compost_kg >= 5.0},
        {"id": "a4", "title": "30 Day Streak", "desc": "Maintained a 30-day sorting streak", "icon": "🔥", "unlocked": streak >= 30},
        {"id": "a5", "title": "Eco Champion", "desc": "Earn 1,000 Eco Points", "icon": "🏆", "unlocked": points >= 1000},
    ]
    for db_a in all_achievements:
        achievements_data.append({
            "id": db_a.get("id"),
            "title": db_a.get("title"),
            "desc": db_a.get("description"),
            "icon": db_a.get("icon") or "⭐",
            "unlocked": db_a.get("id") in unlocked_ids,
        })
    if not achievements_data:
        achievements_data = default_badges

    eco_level = get_eco_level(points)
    joined_date_str = format_iso_date(user.get("created_at"))

    city = user.get("city") or ""
    country = user.get("country") or ""
    loc_str = user.get("location") or (f"{city}, {country}".strip(", ") if (city or country) else "San Francisco, CA")

    socials = user.get("social_links") or {}
    if not isinstance(socials, dict):
        socials = {}
    socials.setdefault("instagram", user.get("instagram") or "@ananya_eco")
    socials.setdefault("linkedin", user.get("linkedin") or "linkedin.com/in/ananyarao")
    socials.setdefault("github", user.get("github") or "github.com/ananyarao")

    profile_payload = {
        "id": user.get("id"),
        "name": user.get("name") or "Ananya Rao",
        "username": user.get("username") or "ananya_eco",
        "email": user.get("email") or "ananya@ecosort.org",
        "phone": user.get("phone") or "",
        "gender": user.get("gender") or "",
        "dob": str(user.get("dob")) if user.get("dob") else "",
        "country": user.get("country") or "",
        "state": user.get("state") or "",
        "city": user.get("city") or "",
        "address": user.get("address") or "",
        "occupation": user.get("occupation") or "Environmental Researcher",
        "website": user.get("website") or "https://ecosort.org",
        "github": user.get("github") or socials.get("github") or "",
        "linkedin": user.get("linkedin") or socials.get("linkedin") or "",
        "instagram": user.get("instagram") or socials.get("instagram") or "",
        "bio": user.get("bio") or "Passionate about zero-waste living, urban gardening, and sustainable composting.",
        "location": loc_str,
        "avatarUrl": user.get("avatar_url"),
        "bannerUrl": user.get("banner_url"),
        "joined": joined_date_str,
        "socialLinks": socials,
        "ecoScore": points,
        "ecoPoints": points,
        "coins": user.get("coins") or points,
        "streakDays": streak,
        "ecoLevel": eco_level,
        "stats": {
            "totalClassified": total_classified,
            "organicCount": organic_count,
            "plasticCount": plastic_count,
            "metalCount": metal_count,
            "glassCount": glass_count,
            "compostCreatedKg": total_compost_kg,
            "treesSaved": trees_saved,
            "carbonSavedKg": carbon_saved_kg,
            "co2ReductionKg": co2_reduction_kg,
            "dailyAverage": round(total_classified / max(streak, 1), 1),
        },
        "achievements": achievements_data,
        "preferences": user.get("preferences") or {
            "email_notifications": True,
            "reward_notifications": True,
            "reminders": True,
            "weekly_reports": True,
            "monthly_reports": True,
            "dark_mode": False
        },
        "privacySettings": user.get("privacy_settings") or {
            "public_profile": True,
            "hide_email": False,
            "hide_activity": False,
            "hide_location": False
        },
        "securitySettings": {
            "twoFactorEnabled": (user.get("security_settings") or {}).get("two_factor_enabled", False),
            "emailVerified": (user.get("security_settings") or {}).get("email_verified", True),
            "lastLoginAt": format_iso_date(user.get("last_login_at") or user.get("created_at")),
            "currentDevice": "Chrome on Windows 11",
            "activeSessions": [
                {"device": "Chrome (Current)", "location": loc_str or "Local", "lastActive": "Just now"}
            ]
        }
    }
    return success(profile_payload)


def update_profile(user_id, data):
    if not user_id or user_id == "demo-user":
        return success(data, "Profile updated (demo mode)")

    user = user_model.find_by_id(user_id)
    if not user:
        return error("User not found", status_code=404)

    new_username = (data.get("username") or "").strip()
    if new_username and new_username != user.get("username"):
        existing = user_model.find_by_username(new_username)
        if existing and existing["id"] != user_id:
            return error("Username is already taken", status_code=400)

    socials = data.get("socialLinks") or {}
    if isinstance(socials, dict):
        if data.get("instagram"): socials["instagram"] = data["instagram"]
        if data.get("linkedin"): socials["linkedin"] = data["linkedin"]
        if data.get("github"): socials["github"] = data["github"]

    allowed_fields = {
        "name": data.get("name"),
        "username": new_username if new_username else None,
        "phone": data.get("phone"),
        "gender": data.get("gender"),
        "dob": data.get("dob") if data.get("dob") else None,
        "country": data.get("country"),
        "state": data.get("state"),
        "city": data.get("city"),
        "address": data.get("address"),
        "occupation": data.get("occupation"),
        "website": data.get("website"),
        "github": data.get("github") or socials.get("github"),
        "linkedin": data.get("linkedin") or socials.get("linkedin"),
        "instagram": data.get("instagram") or socials.get("instagram"),
        "bio": data.get("bio"),
        "location": data.get("location") or (f"{data.get('city', '')}, {data.get('country', '')}".strip(", ")),
        "social_links": socials,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    fields_to_update = {k: v for k, v in allowed_fields.items() if v is not None}

    if not fields_to_update:
        return error("No fields provided to update", status_code=400)

    updated_user = user_model.update_user(user_id, fields_to_update)
    return success(updated_user, "Profile updated successfully")


def upload_photo(user_id, file, photo_type="avatar"):
    try:
        subfolder = "avatars" if photo_type in ["avatar", "photo"] else "banners"
        image_url = upload_service.save_profile_image(file, subfolder=subfolder)

        if user_id and user_id != "demo-user":
            field_name = "avatar_url" if photo_type in ["avatar", "photo"] else "banner_url"
            user_model.update_user(user_id, {field_name: image_url, "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()})

        return success({"url": image_url}, f"{photo_type.capitalize()} uploaded successfully")
    except ValueError as ve:
        return error(str(ve), status_code=400)
    except Exception as e:
        return error(f"Failed to upload {photo_type}: {str(e)}", status_code=500)


def delete_photo(user_id, photo_type="avatar"):
    if user_id and user_id != "demo-user":
        field_name = "avatar_url" if photo_type in ["avatar", "photo"] else "banner_url"
        user_model.update_user(user_id, {field_name: None, "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    return success(None, f"{photo_type.capitalize()} removed")


def get_activity_timeline(user_id=None):
    classifications = classification_model.list_for_user(user_id, limit=20) if user_id and user_id != "demo-user" else []
    compost_logs = compost_model.list_for_user(user_id, limit=20) if user_id and user_id != "demo-user" else []

    timeline = []
    for c in classifications:
        timeline.append({
            "type": "classification",
            "title": f"Classified item as {c.get('predicted_category', 'Waste')}",
            "desc": c.get("detailed_category") or "Waste classification completed",
            "time": format_iso_date(c.get("created_at")),
            "icon": "📷"
        })
    for comp in compost_logs:
        timeline.append({
            "type": "compost",
            "title": f"Logged {comp.get('quantity_kg', 0)}kg of compost",
            "desc": comp.get("description") or "Added to compost tracker",
            "time": format_iso_date(comp.get("created_at") or comp.get("entry_date")),
            "icon": "🌱"
        })

    if not timeline:
        timeline = [
            {
                "type": "classification",
                "title": "Classified item as Organic",
                "desc": "Banana Peel — 98% confidence",
                "time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "icon": "📷"
            },
            {
                "type": "compost",
                "title": "Logged 3.5kg of compost",
                "desc": "Kitchen waste added to backyard bin",
                "time": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "icon": "🌱"
            },
            {
                "type": "system",
                "title": "Account Setup Complete",
                "desc": "Joined the EcoSort sustainable waste management platform.",
                "time": "2026-01-15T00:00:00Z",
                "icon": "✨"
            }
        ]

    timeline.sort(key=lambda x: x.get("time") or "", reverse=True)
    return success(timeline[:30])


def get_stats(user_id=None):
    user = user_model.find_by_id(user_id) if user_id else None
    classifications = classification_model.list_for_user(user_id, limit=500) if user_id and user_id != "demo-user" else []
    compost_logs = compost_model.list_for_user(user_id, limit=500) if user_id and user_id != "demo-user" else []
    
    total_classified = len(classifications) if classifications else 28
    total_compost_kg = sum(float(c.get("quantity_kg", 0)) for c in compost_logs) if compost_logs else 24.5
    streak = (user.get("streak_days") if user else 12) or 12
    
    return success({
        "totalClassified": total_classified,
        "compostCreatedKg": total_compost_kg,
        "treesSaved": round(total_compost_kg * 0.05 + total_classified * 0.01, 1),
        "carbonSavedKg": round(total_compost_kg * 2.5 + total_classified * 0.2, 1),
        "co2ReductionKg": round((total_compost_kg * 2.5 + total_classified * 0.2) * 1.8, 1),
        "dailyAverage": round(total_classified / max(streak, 1), 1)
    })


def get_rewards(user_id=None):
    user = user_model.find_by_id(user_id) if user_id else None
    points = (user.get("eco_points") if user else 350) or 350
    return success({
        "coins": user.get("coins") if user and user.get("coins") else points,
        "redeemedRewards": [],
        "availableRewards": [
            {"id": "r1", "title": "$5 Eco Store Voucher", "cost": 250, "icon": "🎁"},
            {"id": "r2", "title": "Tree Plantation Certificate", "cost": 500, "icon": "🌳"},
            {"id": "r3", "title": "Compost Bin Coupon", "cost": 750, "icon": "📦"},
        ],
        "history": []
    })


def get_achievements(user_id=None):
    user = user_model.find_by_id(user_id) if user_id else None
    points = (user.get("eco_points") if user else 350) or 350
    streak = (user.get("streak_days") if user else 12) or 12
    
    classifications = classification_model.list_for_user(user_id, limit=500) if user_id and user_id != "demo-user" else []
    compost_logs = compost_model.list_for_user(user_id, limit=500) if user_id and user_id != "demo-user" else []
    
    total_classified = len(classifications) if classifications else 28
    total_compost_kg = sum(float(c.get("quantity_kg", 0)) for c in compost_logs) if compost_logs else 24.5

    all_achievements = achievement_model.list_achievements() if hasattr(achievement_model, "list_achievements") else []
    user_badges = achievement_model.list_earned(user_id) if user_id and user_id != "demo-user" and hasattr(achievement_model, "list_earned") else []
    unlocked_ids = {b.get("achievement_id") for b in user_badges} if user_badges else set()

    achievements_data = []
    default_badges = [
        {"id": "a1", "title": "Beginner Recycler", "desc": "Logged your first classified waste item", "icon": "🌱", "unlocked": total_classified >= 1},
        {"id": "a2", "title": "Waste Warrior", "desc": "Classified 10 waste items correctly", "icon": "♻️", "unlocked": total_classified >= 10},
        {"id": "a3", "title": "Earth Saver", "desc": "Log 5kg of organic compost", "icon": "🌍", "unlocked": total_compost_kg >= 5.0},
        {"id": "a4", "title": "30 Day Streak", "desc": "Maintained a 30-day sorting streak", "icon": "🔥", "unlocked": streak >= 30},
        {"id": "a5", "title": "Eco Champion", "desc": "Earn 1,000 Eco Points", "icon": "🏆", "unlocked": points >= 1000},
    ]
    for db_a in all_achievements:
        achievements_data.append({
            "id": db_a.get("id"),
            "title": db_a.get("title"),
            "desc": db_a.get("description"),
            "icon": db_a.get("icon") or "⭐",
            "unlocked": db_a.get("id") in unlocked_ids,
        })
    if not achievements_data:
        achievements_data = default_badges

    return success(achievements_data)



def update_preferences(user_id, prefs):
    if user_id and user_id != "demo-user":
        updated = user_model.update_user(user_id, {"preferences": prefs})
        return success(updated.get("preferences") if updated else prefs, "Preferences saved")
    return success(prefs, "Preferences saved")


def update_privacy(user_id, privacy):
    if user_id and user_id != "demo-user":
        updated = user_model.update_user(user_id, {"privacy_settings": privacy})
        return success(updated.get("privacy_settings") if updated else privacy, "Privacy settings saved")
    return success(privacy, "Privacy settings saved")


def change_password(user_id, data):
    old_pw = data.get("oldPassword")
    new_pw = data.get("newPassword")
    if not old_pw or not new_pw:
        return error("Both current and new password are required", status_code=400)

    if not user_id or user_id == "demo-user":
        return success(None, "Password updated successfully")

    user = user_model.find_by_id(user_id)
    if not user:
        return error("User not found", status_code=404)

    if not werkzeug.security.check_password_hash(user.get("password_hash", ""), old_pw):
        return error("Current password is incorrect", status_code=400)

    new_hash = werkzeug.security.generate_password_hash(new_pw)
    user_model.update_user(user_id, {"password_hash": new_hash})
    return success(None, "Password updated successfully")
