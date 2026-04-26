from flask import Blueprint, jsonify, request
from models.requirement_model import get_all_requirements, get_requirement_by_id

requirements_bp = Blueprint("requirements", __name__)

@requirements_bp.route("/requirements", methods=["GET"])
def list_requirements():
    """Return requirements with optional filtering via query params."""
    try:
        result = get_all_requirements()
        if not result.get("success"):
            return jsonify(result), 500

        data = result["data"]

        priority_filter = request.args.get("priority")
        type_filter = request.args.get("type")
        status_filter = request.args.get("status")
        search_query = request.args.get("search", "").strip().lower()

        if priority_filter:
            data = [r for r in data if r.get("priority") == priority_filter]

        if type_filter:
            data = [r for r in data if r.get("type") == type_filter]

        if status_filter:
            data = [r for r in data if r.get("status") == status_filter]

        if search_query:
            data = [
                r for r in data
                if search_query in (r.get("title") or "").lower()
                or search_query in (r.get("description") or "").lower()
                or search_query in (r.get("module") or "").lower()
            ]

        return jsonify({
            "success": True,
            "count": len(data),
            "filters_applied": {
                "priority": priority_filter,
                "type": type_filter,
                "status": status_filter,
                "search": search_query if search_query else None
            },
            "data": data
        }), 200
    except Exception as e:
        return jsonify({"error": "server_error", "message": str(e)}), 500


@requirements_bp.route("/requirements/<int:req_id>", methods=["GET"])
def get_requirement(req_id):
    """Return a single requirement by ID."""
    try:
        result = get_requirement_by_id(req_id)
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 404
    except Exception as e:
        return jsonify({"error": "server_error", "message": str(e)}), 500


@requirements_bp.route("/stats", methods=["GET"])
def get_stats():
    """Return statistics about requirements."""
    try:
        result = get_all_requirements()
        if not result.get("success"):
            return jsonify(result), 500

        data = result["data"]
        stats = {
            "total": len(data),
            "by_priority": {"P0": 0, "P1": 0, "P2": 0},
            "by_type": {"Feature": 0, "Bug": 0, "Enhancement": 0},
            "by_status": {"Pending": 0, "Approved": 0, "In Review": 0}
        }

        for req in data:
            p = req.get("priority", "P2")
            t = req.get("type", "Feature")
            s = req.get("status", "Pending")

            if p in stats["by_priority"]:
                stats["by_priority"][p] += 1
            if t in stats["by_type"]:
                stats["by_type"][t] += 1
            if s in stats["by_status"]:
                stats["by_status"][s] += 1

        return jsonify({"success": True, "stats": stats}), 200
    except Exception as e:
        return jsonify({"error": "server_error", "message": str(e)}), 500
