
from sqlalchemy.orm import Session

from backend.models import Ticket
from backend.database import SessionLocal


def get_ticket_summary(
    user_id: int,
    role: str,
    status: str | None = None,
    priority: str | None = None,
    limit: int = 10
) -> dict:

    db: Session = SessionLocal()

    try:
        query = db.query(Ticket)

        # Access control
        if role != "admin":
            query = query.filter(
                Ticket.user_id == user_id
            )

        # Optional filters
        if status:
            query = query.filter(
                Ticket.status == status
            )

        if priority:
            query = query.filter(
                Ticket.priority == priority
            )

        # Total matching tickets
        total = query.count()

        # Retrieve limited ticket information
        tickets = (
            query
            .order_by(Ticket.id.desc())
            .limit(max(1, min(limit, 20)))
            .all()
        )

        return {
            "total": total,
            "tickets": [
                {
                    "id": ticket.id,
                    "subject": ticket.subject,
                    "category": ticket.category,
                    "priority": ticket.priority,
                    "status": ticket.status,
                    "created_at": (
                        ticket.created_at.isoformat()
                        if ticket.created_at
                        else None
                    )
                }
                for ticket in tickets
            ]
        }

    finally:
        db.close()
