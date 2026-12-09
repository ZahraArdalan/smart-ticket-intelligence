
from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session

from backend.schemas import (
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
    TicketPredictionRequest,
    TicketPredictionResponse
)

from backend.dependencies import (
    get_db,
    get_current_user,
    require_admin
)

from backend.models import Ticket, User
from backend.ai_service import predict_ticket
from backend.auth_routes import router as auth_router


app = FastAPI(
    title="Smart Ticket Intelligence API",
    description="AI-powered ticket management system",
    version="1.0.0"
)

# Authentication routes
app.include_router(auth_router)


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


# Create a ticket with automatic AI prediction
@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prediction = predict_ticket(
        ticket.subject,
        ticket.description
    )

    new_ticket = Ticket(
        user_id=current_user.id,
        subject=ticket.subject,
        description=ticket.description,
        user_priority=ticket.user_priority.value,
        ai_predicted_priority=prediction["priority"],
        priority=prediction["priority"],
        category=prediction["category"]
    )

    try:
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

    except Exception:
        db.rollback()
        raise

    return new_ticket


# Get only the current user's tickets
@app.get(
    "/tickets",
    response_model=list[TicketResponse]
)
def get_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tickets = (
        db.query(Ticket)
        .filter(Ticket.user_id == current_user.id)
        .order_by(Ticket.id.desc())
        .all()
    )

    return tickets


# Get a ticket by ID (only if it belongs to current user)
@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        )
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# Update ticket status (only the owner's ticket)
@app.patch(
    "/tickets/{ticket_id}/status",
    response_model=TicketResponse
)
def update_ticket_status(
    ticket_id: int,
    update_data: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        )
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    ticket.status = update_data.status.value

    try:
        db.commit()
        db.refresh(ticket)

    except Exception:
        db.rollback()
        raise

    return ticket


# Delete ticket (only the owner's ticket)
@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        )
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    try:
        db.delete(ticket)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return None


# Predict ticket category and priority (authentication required)
@app.post(
    "/ai/predict",
    response_model=TicketPredictionResponse
)
def predict_ticket_endpoint(
    ticket: TicketPredictionRequest,
    current_user: User = Depends(get_current_user)
):
    prediction = predict_ticket(
        ticket.subject,
        ticket.description
    )

    return prediction


# Admin: Get all tickets
@app.get(
    "/admin/tickets",
    response_model=list[TicketResponse]
)
def get_all_tickets(
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin)
):
    tickets = (
        db.query(Ticket)
        .order_by(Ticket.id.desc())
        .all()
    )

    return tickets
