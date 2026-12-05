
from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session

from backend.schemas import TicketCreate, TicketResponse
from backend.dependencies import get_db
from backend.models import Ticket

app = FastAPI(
    title="Smart Ticket Intelligence API",
    description="AI-powered ticket management system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Smart Ticket Intelligence API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db)
):
    new_ticket = Ticket(
        subject=ticket.subject,
        description=ticket.description,
        priority=ticket.priority.value
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket
