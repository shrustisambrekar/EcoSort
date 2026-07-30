from flask import Blueprint, request
from controllers import profile_controller
from middleware.auth_middleware import optional_token_required, token_required

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")


def _get_user_id():
    return request.user.get("user_id") if (hasattr(request, "user") and request.user) else None


@profile_bp.route("", methods=["GET"])
@optional_token_required
def get_profile():
    return profile_controller.get_profile(_get_user_id())


@profile_bp.route("", methods=["PUT"])
@optional_token_required
def update_profile():
    return profile_controller.update_profile(_get_user_id(), request.get_json(silent=True) or {})


@profile_bp.route("/avatar", methods=["POST"])
@profile_bp.route("/photo", methods=["POST"])
@optional_token_required
def upload_avatar():
    file = request.files.get("file") or request.files.get("photo") or request.files.get("avatar")
    if not file:
        return {"status": "error", "message": "No avatar file provided"}, 400
    return profile_controller.upload_photo(_get_user_id(), file, photo_type="avatar")


@profile_bp.route("/avatar", methods=["DELETE"])
@profile_bp.route("/photo", methods=["DELETE"])
@optional_token_required
def delete_avatar():
    return profile_controller.delete_photo(_get_user_id(), photo_type="avatar")


@profile_bp.route("/banner", methods=["POST"])
@optional_token_required
def upload_banner():
    file = request.files.get("file") or request.files.get("banner")
    if not file:
        return {"status": "error", "message": "No banner file provided"}, 400
    return profile_controller.upload_photo(_get_user_id(), file, photo_type="banner")


@profile_bp.route("/banner", methods=["DELETE"])
@optional_token_required
def delete_banner():
    return profile_controller.delete_photo(_get_user_id(), photo_type="banner")


@profile_bp.route("/stats", methods=["GET"])
@optional_token_required
def get_stats():
    return profile_controller.get_stats(_get_user_id())


@profile_bp.route("/activity", methods=["GET"])
@optional_token_required
def get_activity():
    return profile_controller.get_activity_timeline(_get_user_id())


@profile_bp.route("/rewards", methods=["GET"])
@optional_token_required
def get_rewards():
    return profile_controller.get_rewards(_get_user_id())


@profile_bp.route("/achievements", methods=["GET"])
@optional_token_required
def get_achievements():
    return profile_controller.get_achievements(_get_user_id())


@profile_bp.route("/preferences", methods=["PUT"])
@optional_token_required
def update_preferences():
    return profile_controller.update_preferences(_get_user_id(), request.get_json(silent=True) or {})


@profile_bp.route("/privacy", methods=["PUT"])
@optional_token_required
def update_privacy():
    return profile_controller.update_privacy(_get_user_id(), request.get_json(silent=True) or {})


@profile_bp.route("/security/password", methods=["PUT"])
@optional_token_required
def change_password():
    return profile_controller.change_password(_get_user_id(), request.get_json(silent=True) or {})
