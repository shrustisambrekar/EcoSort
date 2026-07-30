"""
EcoSort — Flask backend entry point.

Run with:
    python app.py
(after `pip install -r requirements.txt` and setting up your .env — see README.md)
"""

import logging
from flask import Flask, request, send_from_directory
from config import Config
from utils.response import error as error_response

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

_INSECURE_DEFAULTS = {"dev-secret-change-me-in-production"}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ---- Phase 5: fail loudly (in the logs) if this is about to run in
    # production with a secret nobody bothered to change ----
    if not Config.DEBUG and (Config.SECRET_KEY in _INSECURE_DEFAULTS or Config.JWT_SECRET in _INSECURE_DEFAULTS):
        logger.warning(
            "SECURITY WARNING: FLASK_DEBUG is False (production mode) but SECRET_KEY "
            "and/or JWT_SECRET are still the insecure default from .env.example. "
            "Set real random values before deploying — see README.md / DEPLOYMENT_GUIDE.md."
        )

    # ---- Manual CORS ----
    # A tiny hand-rolled CORS layer instead of the flask-cors package, to
    # keep the dependency list small. The frontend is static pages calling
    # this API from a different origin, so every response needs these
    # headers, and preflight OPTIONS requests need a bare 204 reply.
    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = Config.CORS_ORIGINS
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        return response

    # Answer CORS preflight requests before route dispatch. (Registering a
    # wildcard URL rule for this instead would make Flask/Werkzeug treat
    # every /api/* path as "matched", turning genuine 404s on unknown
    # paths into confusing 405s — a before_request hook avoids that.)
    @app.before_request
    def handle_preflight():
        if request.method == "OPTIONS":
            return "", 204

    # ---- Blueprints ----
    from routes.auth_routes import auth_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.classifier_routes import classifier_bp
    from routes.compost_routes import compost_bp
    from routes.guide_routes import guide_bp
    from routes.rewards_routes import rewards_bp
    from routes.learning_routes import learning_bp
    from routes.profile_routes import profile_bp
    from routes.admin_routes import admin_bp
    from routes.ai_routes import ai_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(classifier_bp)
    app.register_blueprint(compost_bp)
    app.register_blueprint(guide_bp)
    app.register_blueprint(rewards_bp)
    app.register_blueprint(learning_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)

    # ---- Load the AI model exactly once, at startup — never per-request ----
    from services import ai_service
    ai_service.load_model()

    # ---- Serve uploaded images ----
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)

    # ---- Health check ----
    @app.route("/api/health")
    def health():
        return {"status": "ok", "service": "EcoSort backend"}

    # ---- Error handlers (kept in the same JSON envelope as everything else) ----
    @app.errorhandler(404)
    def not_found(_e):
        return error_response("Resource not found", status_code=404)

    @app.errorhandler(405)
    def method_not_allowed(_e):
        return error_response("Method not allowed", status_code=405)

    @app.errorhandler(413)
    def too_large(_e):
        return error_response("File too large (max 10MB)", status_code=413)

    @app.errorhandler(500)
    def server_error(e):
        logger.exception("Unhandled server error: %s", e)
        return error_response("Internal server error", status_code=500)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
