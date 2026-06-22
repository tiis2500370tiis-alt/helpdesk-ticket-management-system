from config import Config

if Config.DATA_BACKEND == "dynamodb":
    from services.dynamodb_service import (
        DynamoDBServiceError as TicketServiceError,
        create_ticket,
        delete_ticket,
        get_all_tickets,
        get_ticket_by_id,
        update_ticket,
    )

    def init_storage():
        return None

else:
    from services.sqlite_service import (
        SQLiteServiceError as TicketServiceError,
        create_ticket,
        delete_ticket,
        get_all_tickets,
        get_ticket_by_id,
        init_database,
        update_ticket,
    )

    def init_storage():
        init_database()
