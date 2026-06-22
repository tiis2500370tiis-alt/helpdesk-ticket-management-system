import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
    DATA_BACKEND = os.getenv("DATA_BACKEND", "sqlite").lower()
    SQLITE_DB_PATH = BASE_DIR / os.getenv("SQLITE_DB_PATH", "data/helpdesk.db")

    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_SESSION_TOKEN = os.getenv("AWS_SESSION_TOKEN")

    DYNAMODB_TABLE = os.getenv("DYNAMODB_TABLE", "HelpdeskTickets")
    LOG_FILE = BASE_DIR / "logs" / "app.log"

    TICKET_CATEGORIES = [
        "Hardware",
        "Software",
        "Network",
        "Email",
        "Access Request",
        "Other",
    ]

    PRIORITIES = ["Low", "Medium", "High"]

    STATUSES = [
        "Open",
        "In Progress",
        "Resolved",
        "Closed",
    ]