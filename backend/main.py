
# ============================================================
# Smart Ticket Intelligence - Main API
# ============================================================
# This file defines all main API endpoints:
# - Authentication
# - Ticket creation and management
# - AI ticket prediction
# - Admin ticket management
# - Telegram notifications
# ============================================================


# 1. Imports
# ------------------------------------------------------------

from fastapi import (
    FastAPI,
    Depends,
    status,
    HTTPException,
    BackgroundTasks
)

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

from backend.notification_service import send_telegram_notification


# 2. FastAPI Application
# ------------------------------------------------------------

app = FastAPI(
    title="Smart Ticket Intelligence API",
    description="AI-powered ticket management system",
    version="1.0.0"
)


# 3. Authentication Routes
# ------------------------------------------------------------
# All authentication endpoints are registered through auth_router.
# Examples:
# POST /auth/register
# POST /auth/login
# GET  /auth/me

app.include_router(auth_router)


# 4. Home Endpoint
# ------------------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Smart Ticket Intelligence API is running"
    }


# 5. Health Check
# ------------------------------------------------------------
# Used to check whether the API is running.

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# 6. Create Ticket + AI Prediction + Telegram Notification
# ------------------------------------------------------------
# Workflow:
# 1. Authenticate the user.
# 2. Receive ticket information.
# 3. Predict category and priority using the AI model.
# 4. Save the ticket in PostgreSQL.
# 5. Schedule a Telegram notification in the background.
#
# Important:
# The ticket is committed BEFORE the notification is scheduled.
# Therefore, a Telegram failure does not roll back ticket creation.

@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket: TicketCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: AI prediction
    prediction = predict_ticket(
        ticket.subject,
        ticket.description
    )

    # Step 2: Create ticket object
    new_ticket = Ticket(
        user_id=current_user.id,
        subject=ticket.subject,
        description=ticket.description,
        user_priority=ticket.user_priority.value,
        ai_predicted_priority=prediction["priority"],
        priority=prediction["priority"],
        category=prediction["category"]
    )

    # Step 3: Save ticket in database
    try:
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

    except Exception:
        db.rollback()
        raise

    # Step 4: Schedule Telegram notification
    # This task runs after the API response is sent.
    background_tasks.add_task(
        send_telegram_notification,
        new_ticket
    )

    # Step 5: Return the created ticket
    return new_ticket


# 7. Get Current User's Tickets
# ------------------------------------------------------------
# Users can only see their own tickets.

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


# 8. Get a Specific Ticket
# ------------------------------------------------------------
# A user can only access a ticket that belongs to them.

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


# 9. Update Ticket Status
# ------------------------------------------------------------
# Users can update the status of their own tickets.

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


# 10. Delete Ticket
# ------------------------------------------------------------
# Users can delete only their own tickets.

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


# 11. AI Ticket Prediction Endpoint
# ------------------------------------------------------------
# Allows an authenticated user to predict ticket category
# and priority without creating a ticket in the database.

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


# 12. Admin: Get All Tickets
# ------------------------------------------------------------
# Only users with the Admin role can access this endpoint.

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
