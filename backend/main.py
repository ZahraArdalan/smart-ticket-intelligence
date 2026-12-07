
from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session

from backend.schemas import (
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
    TicketPredictionRequest,
    TicketPredictionResponse
)

from backend.dependencies import get_db
from backend.models import Ticket
from backend.ai_service import predict_ticket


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


# Create a ticket with automatic AI prediction
@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db)
):

    # Step 1: Get AI predictions
    prediction = predict_ticket(
        ticket.subject,
        ticket.description
    )

    # Step 2: Create a new database record
    new_ticket = Ticket(
        subject=ticket.subject,
        description=ticket.description,

        # Priority selected by the user
        user_priority=ticket.user_priority.value,

        # Priority predicted by the AI model
        ai_predicted_priority=prediction["priority"],

        # Final priority is determined by AI
        priority=prediction["priority"],

        # AI predicted category
        category=prediction["category"]
    )

    # Step 3: Save ticket in PostgreSQL
    try:
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

    except Exception:
        db.rollback()
        raise

    return new_ticket


# Get all tickets
@app.get(
    "/tickets",
    response_model=list[TicketResponse]
)
def get_tickets(
    db: Session = Depends(get_db)
):
    tickets = (
        db.query(Ticket)
        .order_by(Ticket.id.desc())
        .all()
    )

    return tickets


# Get a ticket by ID
@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# Update ticket status
@app.patch(
    "/tickets/{ticket_id}/status",
    response_model=TicketResponse
)
def update_ticket_status(
    ticket_id: int,
    update_data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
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


# Delete a ticket
@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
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


# Predict ticket category and priority without saving
@app.post(
    "/ai/predict",
    response_model=TicketPredictionResponse
)
def predict_ticket_endpoint(
    ticket: TicketPredictionRequest
):
    prediction = predict_ticket(
        ticket.subject,
        ticket.description
    )

    return prediction
