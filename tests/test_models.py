import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from models.requirement_model import save_requirement, get_all_requirements, get_requirement_by_id
from models.db import init_database, get_db_connection


@pytest.fixture(autouse=True)
def setup_db():
    init_database()
    yield


class TestSaveRequirement:
    def test_save_valid_requirement(self, sample_requirement):
        result = save_requirement(sample_requirement)
        assert result["success"] is True
        assert "id" in result
        assert result["id"] > 0

    def test_save_with_minimal_data(self):
        minimal = {"title": "Minimal Test"}
        result = save_requirement(minimal)
        assert result["success"] is True

    def test_save_with_empty_dict(self):
        result = save_requirement({})
        assert result["success"] is True


class TestGetRequirements:
    def test_get_all_returns_list(self):
        result = get_all_requirements()
        assert result["success"] is True
        assert isinstance(result["data"], list)

    def test_get_by_id_existing(self, sample_requirement):
        save_result = save_requirement(sample_requirement)
        new_id = save_result["id"]

        result = get_requirement_by_id(new_id)
        assert result["success"] is True
        assert result["data"]["title"] == sample_requirement["title"]

    def test_get_by_id_not_found(self):
        result = get_requirement_by_id(999999)
        assert result["success"] is False
        assert "error" in result


class TestDataIntegrity:
    def test_required_fields_have_defaults(self):
        result = save_requirement({"title": "Test"})
        assert result["success"] is True

        get_result = get_requirement_by_id(result["id"])
        data = get_result["data"]
        assert data["status"] == "Pending"
        assert data["priority"] is not None

    def test_priorities_are_valid(self):
        result = get_all_requirements()
        valid_priorities = {"P0", "P1", "P2"}
        for req in result["data"]:
            assert req["priority"] in valid_priorities
