"""
Central configuration, loaded from environment variables (see .env.example).
Import `Config` anywhere in the app instead of reading os.environ directly,
so every setting has exactly one place it's defined.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # --- Core Flask ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "True") == "True"
    PORT = int(os.environ.get("PORT", 5000))

    # --- JWT auth ---
    # We use stateless JWTs (not Flask server-side sessions) because the
    # frontend is a set of static pages calling this API via fetch() —
    # a bearer token in an Authorization header is simpler and more robust
    # here than cookie-based sessions, which need same-origin/CORS-credential
    # handling for very little benefit in this architecture.
    JWT_SECRET = os.environ.get("JWT_SECRET", SECRET_KEY)
    JWT_EXP_HOURS = int(os.environ.get("JWT_EXP_HOURS", 24))

    # --- Supabase ---
    # Use the `service_role` key here (server-side only, never exposed to the
    # frontend). It bypasses Row Level Security, which is fine because this
    # Flask app — not Supabase Auth — is the trusted layer enforcing who can
    # do what (see middleware/auth_middleware.py).
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

    # --- File uploads ---
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", os.path.join(os.path.dirname(__file__), "uploads"))
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

    # --- CORS ---
    # The frontend is served separately (opened directly or via a static file
    # server), so we allow cross-origin requests. Lock this down to your
    # actual frontend origin in production.
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")

    # --- AI classifier (Phase 4) ---
    # Path to a trained Keras model (.h5) — produced by ai_model/train.py,
    # or exported directly from Google's Teachable Machine (Export Model ->
    # Tensorflow -> Keras). If this file doesn't exist, services/ai_service.py
    # automatically falls back to a non-ML heuristic so the app keeps
    # running — see AI_SETUP.md.
    AI_MODEL_PATH = os.environ.get(
        "AI_MODEL_PATH", os.path.join(os.path.dirname(__file__), "ai_model", "waste_classifier_model.h5")
    )
    AI_LABELS_PATH = os.environ.get(
        "AI_LABELS_PATH", os.path.join(os.path.dirname(__file__), "ai_model", "labels.txt")
    )
