import logging
from logging.handlers import RotatingFileHandler

from email_validator import EmailNotValidError, validate_email
from flask import Flask, flash, redirect, render_template, request, url_for

from config import Config
from services.ticket_service import (
    TicketServiceError,
    create_ticket,
    delete_ticket,
    get_all_tickets,
    get_ticket_by_id,
    init_storage,
    update_ticket,
)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    configure_logging(app)
    init_storage()

    app.logger.info(
        "Helpdesk Ticket Management System startup using %s backend",
        Config.DATA_BACKEND,
    )

    @app.route("/")
    def dashboard():
        try:
            tickets = get_all_tickets()
            stats = {
                "total": len(tickets),
                "open": count_by_status(tickets, "Open"),
                "in_progress": count_by_status(tickets, "In Progress"),
                "closed": count_by_status(tickets, "Closed"),
            }
            return render_template("dashboard.html", tickets=tickets, stats=stats)
        except TicketServiceError as exc:
            app.logger.exception("Dashboard error")
            return render_template("error.html", message=str(exc)), 500

    @app.route("/tickets/create", methods=["GET", "POST"])
    def create_ticket_view():
        if request.method == "POST":
            form_data = get_ticket_form_data(request.form)
            errors = validate_ticket_form(form_data, include_status=False)

            if errors:
                for error in errors:
                    flash(error, "danger")
                return render_template("create_ticket.html", ticket=form_data), 400

            try:
                ticket = create_ticket(form_data)
                flash("Ticket created successfully.", "success")
                return redirect(url_for("ticket_details", ticket_id=ticket["ticket_id"]))
            except TicketServiceError as exc:
                flash(str(exc), "danger")
                app.logger.exception("Ticket creation failed")

        return render_template("create_ticket.html", ticket={})

    @app.route("/tickets/<ticket_id>")
    def ticket_details(ticket_id):
        try:
            ticket = get_ticket_by_id(ticket_id)
            if not ticket:
                return render_template("error.html", message="Ticket not found."), 404
            return render_template("ticket_details.html", ticket=ticket)
        except TicketServiceError as exc:
            app.logger.exception("Ticket details error")
            return render_template("error.html", message=str(exc)), 500

    @app.route("/tickets/<ticket_id>/edit", methods=["GET", "POST"])
    def edit_ticket(ticket_id):
        try:
            ticket = get_ticket_by_id(ticket_id)
            if not ticket:
                return render_template("error.html", message="Ticket not found."), 404

            if request.method == "POST":
                form_data = get_ticket_form_data(request.form, include_requester=False)
                errors = validate_ticket_form(form_data, include_requester=False, include_status=True)

                if errors:
                    for error in errors:
                        flash(error, "danger")
                    ticket.update(form_data)
                    return render_template("edit_ticket.html", ticket=ticket), 400

                updated_ticket = update_ticket(ticket_id, form_data)
                flash("Ticket updated successfully.", "success")
                return redirect(url_for("ticket_details", ticket_id=updated_ticket["ticket_id"]))

            return render_template("edit_ticket.html", ticket=ticket)
        except TicketServiceError as exc:
            app.logger.exception("Ticket update view error")
            return render_template("error.html", message=str(exc)), 500

    @app.route("/tickets/<ticket_id>/delete", methods=["POST"])
    def delete_ticket_view(ticket_id):
        try:
            delete_ticket(ticket_id)
            flash("Ticket deleted successfully.", "success")
        except TicketServiceError as exc:
            flash(str(exc), "danger")
            app.logger.exception("Ticket deletion failed")

        return redirect(url_for("dashboard"))

    @app.errorhandler(404)
    def not_found(error):
        app.logger.warning("404 error: %s", request.path)
        return render_template("error.html", message="The requested page was not found."), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.exception("Unhandled server error")
        return render_template("error.html", message="An unexpected server error occurred."), 500

    return app


def configure_logging(app):
    Config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )

    file_handler = RotatingFileHandler(
        Config.LOG_FILE,
        maxBytes=1_000_000,
        backupCount=5,
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.setLevel(logging.INFO)

    logging.basicConfig(level=logging.INFO, handlers=[file_handler, stream_handler])
    app.logger.setLevel(logging.INFO)


def count_by_status(tickets, status):
    return sum(1 for ticket in tickets if ticket.get("status") == status)


def get_ticket_form_data(form, include_requester=True):
    data = {
        "title": form.get("title", "").strip(),
        "description": form.get("description", "").strip(),
        "category": form.get("category", "").strip(),
        "priority": form.get("priority", "").strip(),
        "status": form.get("status", "").strip(),
    }

    if include_requester:
        data["requester_name"] = form.get("requester_name", "").strip()
        data["requester_email"] = form.get("requester_email", "").strip()

    return data


def validate_ticket_form(data, include_requester=True, include_status=False):
    errors = []

    if not data.get("title") or len(data["title"]) > 120:
        errors.append("Title is required and must be 120 characters or fewer.")
    if not data.get("description") or len(data["description"]) > 2000:
        errors.append("Description is required and must be 2000 characters or fewer.")
    if data.get("category") not in Config.TICKET_CATEGORIES:
        errors.append("Select a valid category.")
    if data.get("priority") not in Config.PRIORITIES:
        errors.append("Select a valid priority.")
    if include_status and data.get("status") not in Config.STATUSES:
        errors.append("Select a valid status.")

    if include_requester:
        if not data.get("requester_name") or len(data["requester_name"]) > 100:
            errors.append("Requester name is required and must be 100 characters or fewer.")
        try:
            validate_email(data.get("requester_email", ""), check_deliverability=False)
        except EmailNotValidError:
            errors.append("Enter a valid requester email address.")

    return errors


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
