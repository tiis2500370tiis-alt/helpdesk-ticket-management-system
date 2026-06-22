document.addEventListener("DOMContentLoaded", () => {
    const deleteModal = document.getElementById("deleteModal");

    if (!deleteModal) {
        return;
    }

    deleteModal.addEventListener("show.bs.modal", (event) => {
        const button = event.relatedTarget;
        const ticketId = button.getAttribute("data-ticket-id");
        const ticketTitle = button.getAttribute("data-ticket-title");
        const titleTarget = document.getElementById("deleteTicketTitle");
        const form = document.getElementById("deleteTicketForm");

        titleTarget.textContent = ticketTitle;
        form.action = `/tickets/${ticketId}/delete`;
    });
});
