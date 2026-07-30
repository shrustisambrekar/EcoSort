from flask import Blueprint, request, jsonify
from controllers import ai_controller
from middleware.auth_middleware import token_required

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@ai_bp.route("/classify", methods=["POST"])
@token_required
def classify():
    file_storage = request.files.get("image")
    if not file_storage:
        return jsonify({"status": "error", "message": "No image file provided under the 'image' field"}), 422
    return ai_controller.classify_with_ai(request.user["user_id"], file_storage, request.host_url)
