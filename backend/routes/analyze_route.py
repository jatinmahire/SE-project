from flask import Blueprint, request, jsonify
from services.ai_service import process_requirement
from models.requirement_model import save_requirement, get_all_requirements

analyze_bp = Blueprint("analyze", __name__)

@analyze_bp.route("/analyze", methods=["POST"])
def analyze():
    """Receive user message, get AI response, save to DB, return result."""
    try:
        data = request.get_json()

        if not data or "message" not in data:
            return jsonify({"error": "Missing 'message' field"}), 400

        user_input = data["message"].strip()

        if not user_input:
            return jsonify({"error": "Message cannot be empty"}), 400

        if len(user_input) > 2000:
            return jsonify({"error": "Message too long (max 2000 chars)"}), 400

        ai_result = process_requirement(user_input)

        if "error" in ai_result:
            return jsonify(ai_result), 500

        if ai_result.get("success") and ai_result.get("data"):
            requirement_data = ai_result["data"]

            save_result = save_requirement(requirement_data)

            if save_result.get("success"):
                requirement_data["id"] = save_result["id"]
                requirement_data["saved"] = True
            else:
                requirement_data["saved"] = False
                requirement_data["save_error"] = save_result.get("error", "Unknown DB error")

            return jsonify({
                "success": True,
                "data": requirement_data
            }), 200

        return jsonify({"error": "unexpected", "message": "Unexpected AI response"}), 500

    except Exception as e:
        return jsonify({"error": "server_error", "message": str(e)}), 500
