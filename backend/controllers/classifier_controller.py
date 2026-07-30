import os
import logging
from models import category_model, classification_model
from services.file_service import save_upload
from services.points_service import award_points, POINTS, check_and_award_achievements
from services import ai_service
from config import Config
from utils.response import success, error

logger = logging.getLogger(__name__)


def upload_image(file_storage, request_host_url):
    filename, err = save_upload(file_storage)
    if err:
        return error(err, status_code=422)

    image_url = f"{request_host_url.rstrip('/')}/uploads/{filename}"
    return success({"filename": filename, "imageUrl": image_url}, "Image uploaded successfully", 201)


def classify(user_id, image_url):
    filepath = _filepath_from_image_url(image_url)

    try:
        result = ai_service.predict(filepath)
    except Exception as exc:  # noqa: BLE001 — a bad/corrupt image shouldn't 500 the whole request
        logger.exception("AI prediction failed for %s", filepath)
        return error("Prediction failed — the image may be corrupted or in an unsupported format.", status_code=500)

    # `category`/`type` stay at the coarse level (compostable/recyclable/
    # landfill/hazardous) — the same 4 values Phase 2's chip styling and
    # Phase 3's dashboard aggregation already depend on. The AI's more
    # specific prediction (e.g. "Fruit Peels") rides along as new,
    # additive fields the existing frontend simply doesn't read yet.
    coarse = category_model.find_by_type(result["coarse_type"])
    coarse_name = coarse["name"] if coarse else result["coarse_type"].title()

    record = classification_model.create_classification(
        user_id, image_url, result["coarse_type"], result["confidence"],
        detailed_category=result["category"],
        biodegradable=result["biodegradable"],
        compostable=result["compostable"],
        estimated_compost_time=result["estimated_compost_time"],
        disposal_instruction=result["disposal_instruction"],
    )
    award_points(user_id, POINTS["classification"])
    check_and_award_achievements(user_id)

    data = {
        "id": record["id"] if record else None,
        "category": coarse_name,
        "type": result["coarse_type"],
        "confidence": result["confidence"],
        "description": f"Identified as likely {result['category'].lower()} based on visual features.",
        "disposalRecommendation": result["disposal_instruction"],
        "compostable": result["compostable"],
        "imageUrl": image_url,
        # New in Phase 4 — additive, existing frontend code ignores unknown fields
        "detailedCategory": result["category"],
        "biodegradable": result["biodegradable"],
        "estimatedCompostTime": result["estimated_compost_time"],
        "modelSource": result["model_source"],
    }
    return success(data, "Image classified successfully")


def _filepath_from_image_url(image_url):
    filename = image_url.rstrip("/").rsplit("/", 1)[-1]
    return os.path.join(Config.UPLOAD_FOLDER, filename)


def get_history(user_id):
    return success(classification_model.list_for_user(user_id))


def delete_history_item(classification_id, user_id):
    classification_model.delete_classification(classification_id, user_id)
    return success(None, "Classification removed")
