"""
AI classification service.

Real path: on startup, load_model() (called once from app.py's create_app)
loads a Keras model from Config.AI_MODEL_PATH — either one produced by
ai_model/train.py, or a Keras (.h5) model exported directly from Google's
Teachable Machine ("Export Model" -> Tensorflow -> Keras). Both use the
same 224x224 / [-1, 1]-normalized input convention, so either drops in
without touching this file.

Fallback path: if no model file is present yet, or tensorflow isn't
installed, prediction falls back to a small deterministic, non-ML color
heuristic (see _heuristic_predict) so `python app.py` still runs and the
full upload -> predict -> store -> display pipeline is testable today.
This fallback is NOT a trained classifier and makes no accuracy claims —
see AI_SETUP.md for how to replace it with a real model.
"""

import os
import logging

from config import Config
from ai_model.category_reference import CLASS_NAMES, get_reference

logger = logging.getLogger(__name__)

_model = None
_class_names = list(CLASS_NAMES)


def load_model():
    """
    Loads the trained model exactly once. Called from app.py at process
    startup — never per-request. Never raises: any failure just leaves the
    service in fallback mode with a clear log message explaining why.
    """
    global _model, _class_names

    model_path = Config.AI_MODEL_PATH
    labels_path = Config.AI_LABELS_PATH

    if not os.path.exists(model_path):
        logger.warning(
            "[ai_service] No trained model found at %s — using the fallback "
            "heuristic classifier for now. See AI_SETUP.md to train one or "
            "drop in a Teachable Machine export.",
            model_path,
        )
        return

    try:
        import tensorflow as tf
    except ImportError:
        logger.warning(
            "[ai_service] A model file exists at %s but tensorflow is not "
            "installed (`pip install -r requirements.txt`) — using the "
            "fallback heuristic classifier until it is.",
            model_path,
        )
        return

    try:
        _model = tf.keras.models.load_model(model_path)

        if os.path.exists(labels_path):
            labels = []
            with open(labels_path) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    # Teachable Machine's labels.txt lines look like "0 Fruit Peels"
                    parts = line.split(" ", 1)
                    labels.append(parts[1] if len(parts) == 2 and parts[0].isdigit() else line)
            if labels:
                _class_names = labels

        logger.info("[ai_service] Loaded trained model from %s (%d classes)", model_path, len(_class_names))
    except Exception as exc:  # noqa: BLE001 — deliberately broad: never let a bad model file crash startup
        logger.warning(
            "[ai_service] Failed to load model at %s (%s) — using the fallback heuristic classifier.",
            model_path, exc,
        )
        _model = None


def is_using_fallback():
    return _model is None


def predict(image_path):
    """
    Returns a unified prediction dict regardless of which path produced it:
    {category, confidence, coarse_type, biodegradable, compostable,
     estimated_compost_time, disposal_instruction, model_source, recommendation}
    """
    if _model is not None:
        category, confidence = _predict_with_model(image_path)
        source = "trained_model"
    else:
        category, confidence = _heuristic_predict(image_path)
        source = "fallback_heuristic"

    from services.recommendation_engine import get_recommendation
    rec = get_recommendation(category)
    return {
        "category": rec.get("label", category),
        "confidence": confidence,
        "coarse_type": rec.get("coarse_type", "landfill"),
        "biodegradable": rec.get("biodegradable", False),
        "compostable": rec.get("compostable", False),
        "estimated_compost_time": rec.get("decomposition_time", "N/A"),
        "disposal_instruction": rec.get("instructions", ["Dispose properly"])[-1],
        "model_source": source,
        "recommendation": rec,
    }


def _predict_with_model(image_path):
    import numpy as np
    from PIL import Image

    img = Image.open(image_path).convert("RGB").resize((224, 224))
    arr = np.asarray(img).astype("float32")
    arr = (arr / 127.5) - 1  # Teachable Machine / MobileNetV2-style normalization to [-1, 1]
    batch = np.expand_dims(arr, axis=0)

    preds = _model.predict(batch, verbose=0)[0]
    idx = int(preds.argmax())
    confidence = round(float(preds[idx]) * 100, 1)
    category = _class_names[idx] if idx < len(_class_names) else "Other"
    return category, confidence


def _heuristic_predict(image_path):
    """
    Deterministic, non-ML placeholder: buckets the image by average color,
    saturation, and a simple texture (pixel variance) measure. Same image
    in -> same category out, unlike random guessing — but this is NOT a
    trained classifier and its accuracy on real waste photos is not
    validated. It exists purely so the pipeline works before a real model
    is in place. See AI_SETUP.md.
    """
    import numpy as np
    from PIL import Image

    img = Image.open(image_path).convert("RGB").resize((64, 64))
    arr = np.asarray(img).astype("float32") / 255.0

    r, g, b = float(arr[:, :, 0].mean()), float(arr[:, :, 1].mean()), float(arr[:, :, 2].mean())
    brightness = (r + g + b) / 3
    texture = float(arr.mean(axis=2).std())  # low = flat/uniform, high = organic/textured
    max_c, min_c = max(r, g, b), min(r, g, b)
    saturation = 0.0 if max_c == 0 else (max_c - min_c) / max_c

    if saturation < 0.08 and brightness > 0.55 and texture < 0.02:
        category = "Metal"
    elif saturation < 0.15 and brightness > 0.45 and texture < 0.02:
        category = "Glass"
    elif g > r and g > b and texture > 0.005:
        category = "Garden Waste"
    elif g > r and g > b:
        category = "Vegetable Waste"
    elif r > 0.5 and r > b and g < r and texture > 0.005:
        category = "Fruit Peels"
    elif brightness > 0.55 and saturation < 0.35 and texture < 0.02 and r >= b:
        category = "Paper"
    elif brightness < 0.25 and saturation < 0.2:
        category = "Metal" if texture < 0.02 else "Hazardous"
    elif saturation > 0.35 and brightness > 0.4:
        category = "Plastic"
    else:
        category = "Other"

    confidence = round(55 + min(20, texture * 100), 1)  # deliberately modest — this isn't a real probability
    return category, confidence
