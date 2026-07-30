from flask import Blueprint, request
from controllers import classifier_controller
from middleware.auth_middleware import token_required
from utils.response import error

classifier_bp = Blueprint("classifier", __name__, url_prefix="/api")


@classifier_bp.route("/upload-image", methods=["POST"])
@token_required
def upload_image_route():
    file_storage = request.files.get("image")
    if not file_storage:
        return error("No image file provided under the 'image' field", status_code=422)
    return classifier_controller.upload_image(file_storage, request.host_url)


@classifier_bp.route("/classify", methods=["POST"])
@token_required
def classify_route():
    data = request.get_json(silent=True) or {}
    image_url = data.get("imageUrl")
    if not image_url:
        return error("imageUrl is required (from POST /upload-image)", status_code=422)
    return classifier_controller.classify(request.user["user_id"], image_url)


@classifier_bp.route("/classify/history", methods=["GET"])
@token_required
def history_route():
    return classifier_controller.get_history(request.user["user_id"])


@classifier_bp.route("/classify/history/<classification_id>", methods=["DELETE"])
@token_required
def delete_history_route(classification_id):
    return classifier_controller.delete_history_item(classification_id, request.user["user_id"])
