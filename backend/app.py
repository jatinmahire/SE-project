from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
import sys
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from routes.analyze_route import analyze_bp
from routes.requirements_route import requirements_bp
from models.db import init_database

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="/frontend")
CORS(app)

app.register_blueprint(analyze_bp, url_prefix="/api")
app.register_blueprint(requirements_bp, url_prefix="/api")

# Initialize DB when module is imported (needed for pytest and production)
init_database()

@app.route("/")
def home():
    """Serve index HTML for browser; return JSON when testing."""
    if app.config.get("TESTING"):
        return jsonify({"status": "running", "service": "ai-requirements-backend"})
    return send_from_directory(os.path.join(FRONTEND_DIR, "pages"), "index.html")

@app.route("/chat")
def chat():
    return send_from_directory(os.path.join(FRONTEND_DIR, "pages"), "chat.html")

@app.route("/dashboard")
def dashboard():
    return send_from_directory(os.path.join(FRONTEND_DIR, "pages"), "dashboard.html")

@app.route("/health")
def health():
    return {"status": "ok", "service": "ai-requirements-backend"}

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "not_found",
        "message": "The requested endpoint does not exist"
    }), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({
        "error": "method_not_allowed",
        "message": "HTTP method not allowed for this endpoint"
    }), 405

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({
        "error": "internal_server_error",
        "message": "An unexpected error occurred"
    }), 500

@app.errorhandler(Exception)
def handle_exception(e):
    logger.error(f"Unhandled exception: {e}", exc_info=True)
    return jsonify({
        "error": "server_error",
        "message": str(e)
    }), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    logger.info(f"Starting server on port {port}")
    app.run(debug=True, port=port)
