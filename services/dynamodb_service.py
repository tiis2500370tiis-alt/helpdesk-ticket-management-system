import logging
from datetime import datetime, timezone
from uuid import uuid4

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from config import Config


logger = logging.getLogger(__name__)


class DynamoDBServiceError(Exception):
    """Raised when a DynamoDB operation fails."""


def _table():
    session_kwargs = {
        "region_name": Config.AWS_REGION
    }

    if (
        Config.AWS_ACCESS_KEY_ID
        and Config.AWS_SECRET_ACCESS_KEY
        and Config.AWS_SESSION_TOKEN
    ):
        session_kwargs["aws_access_key_id"] = Config.AWS_ACCESS_KEY_ID
        session_kwargs["aws_secret_access_key"] = Config.AWS_SECRET_ACCESS_KEY
        session_kwargs["aws_session_token"] = Config.AWS_SESSION_TOKEN

    dynamodb = boto3.resource("dynamodb", **session_kwargs)
    return dynamodb.Table(Config.DYNAMODB_TABLE)


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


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
        _table().put_item(Item=item)
        logger.info("Ticket created: %s", ticket_id)
        return item
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to create ticket")
        raise DynamoDBServiceError("Unable to create ticket.") from exc


def get_all_tickets():
    try:
        response = _table().scan()
        items = response.get("Items", [])

        while "LastEvaluatedKey" in response:
            response = _table().scan(ExclusiveStartKey=response["LastEvaluatedKey"])
            items.extend(response.get("Items", []))

        return sorted(items, key=lambda item: item.get("created_at", ""), reverse=True)
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to fetch tickets")
        raise DynamoDBServiceError("Unable to fetch tickets.") from exc


def get_ticket_by_id(ticket_id):
    try:
        response = _table().get_item(Key={"ticket_id": ticket_id})
        return response.get("Item")
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to fetch ticket: %s", ticket_id)
        raise DynamoDBServiceError("Unable to fetch ticket.") from exc


def update_ticket(ticket_id, ticket_data):
    try:
        response = _table().update_item(
            Key={"ticket_id": ticket_id},
            UpdateExpression=(
                "SET title = :title, description = :description, "
                "category = :category, priority = :priority, "
                "#ticket_status = :status, updated_at = :updated_at"
            ),
            ExpressionAttributeNames={"#ticket_status": "status"},
            ExpressionAttributeValues={
                ":title": ticket_data["title"],
                ":description": ticket_data["description"],
                ":category": ticket_data["category"],
                ":priority": ticket_data["priority"],
                ":status": ticket_data["status"],
                ":updated_at": _utc_now(),
            },
            ReturnValues="ALL_NEW",
        )
        logger.info("Ticket updated: %s", ticket_id)
        return response.get("Attributes")
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to update ticket: %s", ticket_id)
        raise DynamoDBServiceError("Unable to update ticket.") from exc


def delete_ticket(ticket_id):
    try:
        _table().delete_item(Key={"ticket_id": ticket_id})
        logger.info("Ticket deleted: %s", ticket_id)
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Failed to delete ticket: %s", ticket_id)
        raise DynamoDBServiceError("Unable to delete ticket.") from exc
