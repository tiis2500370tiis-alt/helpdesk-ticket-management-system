import logging
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from config import Config


logger = logging.getLogger(__name__)


class SQLiteServiceError(Exception):
    """Raised when a SQLite operation fails."""


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _connection():
    Config.SQLITE_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(Config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row):
    return dict(row) if row else None


def init_database():
    try:
        with _connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL,
                    requester_name TEXT NOT NULL,
                    requester_email TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
        logger.info("SQLite database ready: %s", Config.SQLITE_DB_PATH)
    except sqlite3.Error as exc:
        logger.exception("Failed to initialize SQLite database")
        raise SQLiteServiceError("Unable to initialize local database.") from exc


def create_ticket(ticket_data):
    ticket_id = str(uuid4())
    now = _utc_now()
    item = {
        "ticket_id": ticket_id,
        "title": ticket_data["title"],
        "description": ticket_data["description"],
        "category": ticket_data["category"],
        "priority": ticket_data["priority"],
        "status": "Open",
        "requester_name": ticket_data["requester_name"],
        "requester_email": ticket_data["requester_email"],
        "created_at": now,
        "updated_at": now,
    }

    try:
        init_database()
        with _connection() as conn:
            conn.execute(
                """
                INSERT INTO tickets (
                    ticket_id, title, description, category, priority, status,
                    requester_name, requester_email, created_at, updated_at
                )
                VALUES (
                    :ticket_id, :title, :description, :category, :priority, :status,
                    :requester_name, :requester_email, :created_at, :updated_at
                )
                """,
                item,
            )
        logger.info("Ticket created locally: %s", ticket_id)
        return item
    except sqlite3.Error as exc:
        logger.exception("Failed to create local ticket")
        raise SQLiteServiceError("Unable to create ticket in local database.") from exc


def get_all_tickets():
    try:
        init_database()
        with _connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tickets ORDER BY created_at DESC"
            ).fetchall()
        return [_row_to_dict(row) for row in rows]
    except sqlite3.Error as exc:
        logger.exception("Failed to fetch local tickets")
        raise SQLiteServiceError("Unable to fetch tickets from local database.") from exc


def get_ticket_by_id(ticket_id):
    try:
        init_database()
        with _connection() as conn:
            row = conn.execute(
                "SELECT * FROM tickets WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()
        return _row_to_dict(row)
    except sqlite3.Error as exc:
        logger.exception("Failed to fetch local ticket: %s", ticket_id)
        raise SQLiteServiceError("Unable to fetch ticket from local database.") from exc


def update_ticket(ticket_id, ticket_data):
    updated_at = _utc_now()

    try:
        init_database()
        with _connection() as conn:
            conn.execute(
                """
                UPDATE tickets
                SET title = ?,
                    description = ?,
                    category = ?,
                    priority = ?,
                    status = ?,
                    updated_at = ?
                WHERE ticket_id = ?
                """,
                (
                    ticket_data["title"],
                    ticket_data["description"],
                    ticket_data["category"],
                    ticket_data["priority"],
                    ticket_data["status"],
                    updated_at,
                    ticket_id,
                ),
            )
        logger.info("Ticket updated locally: %s", ticket_id)
        return get_ticket_by_id(ticket_id)
    except sqlite3.Error as exc:
        logger.exception("Failed to update local ticket: %s", ticket_id)
        raise SQLiteServiceError("Unable to update ticket in local database.") from exc


def delete_ticket(ticket_id):
    try:
        init_database()
        with _connection() as conn:
            conn.execute("DELETE FROM tickets WHERE ticket_id = ?", (ticket_id,))
        logger.info("Ticket deleted locally: %s", ticket_id)
    except sqlite3.Error as exc:
        logger.exception("Failed to delete local ticket: %s", ticket_id)
        raise SQLiteServiceError("Unable to delete ticket from local database.") from exc
