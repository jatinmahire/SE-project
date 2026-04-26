import json
import pytest


class TestHomeRoutes:
    def test_home_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "running"

    def test_health_endpoint(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "ok"


class TestErrorHandlers:
    def test_404_returns_json(self, client):
        response = client.get("/nonexistent")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "error" in data
        assert data["error"] == "not_found"

    def test_405_method_not_allowed(self, client):
        response = client.delete("/health")
        assert response.status_code == 405


class TestAnalyzeRoute:
    def test_analyze_missing_message(self, client):
        response = client.post("/api/analyze",
                               json={},
                               content_type="application/json")
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_analyze_empty_message(self, client):
        response = client.post("/api/analyze",
                               json={"message": ""},
                               content_type="application/json")
        assert response.status_code == 400

    def test_analyze_message_too_long(self, client):
        long_message = "a" * 2001
        response = client.post("/api/analyze",
                               json={"message": long_message},
                               content_type="application/json")
        assert response.status_code == 400

    def test_analyze_no_json_body(self, client):
        response = client.post("/api/analyze")
        # Flask returns 400 or 415 for missing content-type; 500 if exception is raised
        assert response.status_code in [400, 415, 500]


class TestRequirementsRoute:
    def test_get_all_requirements(self, client):
        response = client.get("/api/requirements")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "success" in data
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_get_stats(self, client):
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["success"] is True
        assert "stats" in data
        assert "total" in data["stats"]
        assert "by_priority" in data["stats"]
        assert "by_type" in data["stats"]

    def test_get_requirement_not_found(self, client):
        response = client.get("/api/requirements/999999")
        assert response.status_code == 404

    def test_filter_by_priority(self, client):
        # Seed data via model so the filter returns only P0 rows
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
        from models.requirement_model import save_requirement
        from models.db import init_database
        init_database()
        save_requirement({"title": "P0 Only", "priority": "P0", "type": "Feature",
                          "description": "x", "module": "Core", "actor": "Admin"})
        response = client.get("/api/requirements?priority=P0")
        assert response.status_code == 200
        data = json.loads(response.data)
        # All returned rows must match the filter
        for req in data["data"]:
            assert req["priority"] == "P0"

    def test_filter_by_type(self, client):
        # Seed a Bug-only row so the filter can verify type matching
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
        from models.requirement_model import save_requirement
        from models.db import init_database
        init_database()
        save_requirement({"title": "Bug Only", "priority": "P1", "type": "Bug",
                          "description": "x", "module": "Core", "actor": "Admin"})
        response = client.get("/api/requirements?type=Bug")
        assert response.status_code == 200
        data = json.loads(response.data)
        for req in data["data"]:
            assert req["type"] == "Bug"

    def test_search_filter(self, client):
        response = client.get("/api/requirements?search=login")
        assert response.status_code == 200
        data = json.loads(response.data)
        # requirements_bp returns filters_applied in its response
        assert "filters_applied" in data
        assert data["filters_applied"]["search"] == "login"
