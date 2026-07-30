"""
Business logic for the new POST /api/ai/classify endpoint (Phase 4).

Note on response shape: every other endpoint in this API uses the
{status, message, data, errors} envelope (see utils/response.py) — this
one deliberately does NOT, because the Phase 4 spec asked for this exact
shape:
    {"status": "success", "prediction": {category, confidence, ...}}
Kept as its own small envelope here rather than forced into the shared
one, since matching what was explicitly asked for matters more than
internal consistency for a single, self-contained new endpoint.
"""

import logging
from flask import jsonify

from models import classification_model
from services import ai_service
from services.file_service import save_upload_ai
from services.points_service import award_points, POINTS, check_and_award_achievements

logger = logging.getLogger(__name__)


def classify_with_ai(user_id, file_storage, request_host_url):
    filename, err = save_upload_ai(file_storage)
    if err:
        return jsonify({"status": "error", "message": err}), 422

    image_url = f"{request_host_url.rstrip('/')}/uploads/{filename}"
    filepath_on_disk = _resolve_upload_path(filename)

    try:
        result = ai_service.predict(filepath_on_disk)
    except Exception as exc:  # noqa: BLE001 — a bad/corrupt image or prediction error shouldn't 500 the app
        logger.exception("AI prediction failed for %s", filepath_on_disk)
        return jsonify({"status": "error", "message": "Prediction failed — the image may be corrupted or in an unsupported format."}), 500

    classification_model.create_classification(
        user_id=user_id,
        image_url=image_url,
        category_type=result["coarse_type"],       # keeps predicted_category compatible with existing dashboard aggregation
        confidence=result["confidence"],
        detailed_category=result["category"],
        biodegradable=result["biodegradable"],
        compostable=result["compostable"],
        estimated_compost_time=result["estimated_compost_time"],
        disposal_instruction=result["disposal_instruction"],
        image_filename=filename,
    )
    award_points(user_id, POINTS["classification"])
    check_and_award_achievements(user_id)

    return jsonify({
        "status": "success",
        "prediction": {
            "category": result["category"],
            "confidence": result["confidence"],
            "biodegradable": result["biodegradable"],
            "compostable": result["compostable"],
            "estimated_compost_time": result["estimated_compost_time"],
            "disposal_instruction": result["disposal_instruction"],
        },
    }), 200


def _resolve_upload_path(filename):
    from config import Config
    import os
    return os.path.join(Config.UPLOAD_FOLDER, filename)
