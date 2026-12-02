from fastapi import FastAPI
from backend.schemas import TicketCreate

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


@app.post("/tickets")
def create_ticket(ticket: TicketCreate):

    return {
        "message": "Ticket received successfully",
        "ticket": ticket
    }