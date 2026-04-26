import pytest
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from services.ai_service import process_requirement


class TestInputValidation:
    def test_empty_input_returns_error(self):
        result = process_requirement("")
        assert "error" in result
        assert result["error"] == "empty_input"

    def test_whitespace_only_input(self):
        result = process_requirement("   ")
        assert "error" in result

    def test_none_input(self):
        result = process_requirement(None)
        assert "error" in result


class TestAPIKeyValidation:
    @patch.dict(os.environ, {"API_KEY": "your_api_key_here"})
    def test_placeholder_key_rejected(self):
        import importlib
        from services import ai_service
        importlib.reload(ai_service)
        result = ai_service.process_requirement("test message")
        assert "error" in result


class TestAIResponseHandling:
    @patch("services.ai_service.requests.post")
    def test_successful_ai_response(self, mock_post):
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": '{"title":"Test","description":"Test desc","type":"Feature","priority":"P1","module":"Auth","actor":"User","formalization":"test","acceptance_criteria":[],"dependencies":[]}'
                }
            }]
        }
        mock_post.return_value = mock_response

        with patch("services.ai_service.API_KEY", "valid_key"):
            result = process_requirement("Add login feature")
            assert result.get("success") is True
            assert result["data"]["title"] == "Test"

    @patch("services.ai_service.requests.post")
    def test_invalid_priority_corrected(self, mock_post):
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": '{"title":"Test","description":"Test","type":"Feature","priority":"INVALID","module":"X","actor":"X","formalization":"x"}'
                }
            }]
        }
        mock_post.return_value = mock_response

        with patch("services.ai_service.API_KEY", "valid_key"):
            result = process_requirement("test")
            assert result["data"]["priority"] == "P2"

    @patch("services.ai_service.requests.post")
    def test_timeout_handled(self, mock_post):
        import requests as req
        mock_post.side_effect = req.exceptions.Timeout()

        with patch("services.ai_service.API_KEY", "valid_key"):
            result = process_requirement("test")
            assert result["error"] == "timeout"

    @patch("services.ai_service.requests.post")
    def test_connection_error_handled(self, mock_post):
        import requests as req
        mock_post.side_effect = req.exceptions.ConnectionError()

        with patch("services.ai_service.API_KEY", "valid_key"):
            result = process_requirement("test")
            assert result["error"] == "connection_failed"
