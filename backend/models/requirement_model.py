from models.db import get_db_connection, close_connection

def save_requirement(data):
    """Save a structured requirement to the database."""
    connection = get_db_connection()
    if not connection:
        return {"success": False, "error": "Database connection failed"}

    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO requirements
            (title, description, type, priority, module, actor, formalization, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        values = (
            data.get("title", "Untitled"),
            data.get("description", ""),
            data.get("type", "Feature"),
            data.get("priority", "P2"),
            data.get("module", "General"),
            data.get("actor", "User"),
            data.get("formalization", ""),
            "Pending"
        )
        cursor.execute(query, values)
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return {"success": True, "id": new_id}

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        close_connection(connection)


def get_all_requirements():
    """Fetch all requirements from database."""
    connection = get_db_connection()
    if not connection:
        return {"success": False, "error": "Database connection failed", "data": []}

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM requirements ORDER BY created_at DESC")
        rows = cursor.fetchall()
        results = [dict(row) for row in rows]
        cursor.close()
        return {"success": True, "data": results}

    except Exception as e:
        return {"success": False, "error": str(e), "data": []}
    finally:
        close_connection(connection)


def get_requirement_by_id(req_id):
    """Fetch a single requirement by ID."""
    connection = get_db_connection()
    if not connection:
        return {"success": False, "error": "Database connection failed"}

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM requirements WHERE id = ?", (req_id,))
        row = cursor.fetchone()
        cursor.close()

        if not row:
            return {"success": False, "error": "Requirement not found"}

        return {"success": True, "data": dict(row)}

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        close_connection(connection)
