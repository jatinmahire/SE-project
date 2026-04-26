import sqlite3
import os

_default_db_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "database", "app.db"
)

def _get_db_path():
    """Return DB path — uses DB_PATH_OVERRIDE if set (for testing)."""
    return os.environ.get("DB_PATH_OVERRIDE", _default_db_path)

def get_db_connection():
    """Create and return a SQLite database connection."""
    try:
        connection = sqlite3.connect(_get_db_path())
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def close_connection(connection):
    """Safely close a database connection."""
    if connection:
        connection.close()

def test_connection():
    """Test if database connection works."""
    conn = get_db_connection()
    if conn:
        close_connection(conn)
        return True
    return False

def init_database():
    """Initialize database with schema if not exists."""
    db_path = _get_db_path()
    schema_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "database", "schema.sql"
    )

    if not os.path.exists(schema_path):
        print(f"Schema file not found: {schema_path}")
        return False

    try:
        connection = sqlite3.connect(db_path)
        with open(schema_path, "r") as f:
            schema_sql = f.read()
        connection.executescript(schema_sql)
        connection.commit()
        connection.close()
        print(f"Database initialized at: {db_path}")
        return True
    except Exception as e:
        print(f"Database init error: {e}")
        return False
