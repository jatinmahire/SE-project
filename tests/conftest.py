import pytest
import sys
import os
import tempfile
import importlib

# Ensure backend is on sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))


@pytest.fixture
def app():
    """Create isolated Flask test app using a fresh temp SQLite database."""
    tmp_db = tempfile.mktemp(suffix=".db")
    os.environ["DB_PATH_OVERRIDE"] = tmp_db

    # Re-import db module so _get_db_path() picks up the new override
    import models.db as db_module
    importlib.reload(db_module)
    db_module.init_database()

    # Import app after DB is set up
    import app as flask_app_module
    importlib.reload(flask_app_module)
    flask_app = flask_app_module.app
    flask_app.config["TESTING"] = True

    yield flask_app

    # Cleanup temp DB
    if os.path.exists(tmp_db):
        os.remove(tmp_db)
    os.environ.pop("DB_PATH_OVERRIDE", None)


@pytest.fixture
def client(app):
    """Create Flask test client."""
    return app.test_client()


@pytest.fixture
def sample_requirement():
    """Sample requirement data for testing."""
    return {
        "title": "Test Login Feature",
        "description": "Test description for login",
        "type": "Feature",
        "priority": "P1",
        "module": "Authentication",
        "actor": "User",
        "formalization": "/*@ requires user != null; @*/",
        "acceptance_criteria": ["Criterion 1", "Criterion 2"],
        "dependencies": []
    }
