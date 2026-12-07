
from enum import Enum
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TicketPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TicketStatus(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


# Input schema for creating a ticket
class TicketCreate(BaseModel):

    subject: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5
    )

    user_priority: TicketPriority


# Output schema for a ticket
class TicketResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    description: str

    user_priority: TicketPriority
    ai_predicted_priority: TicketPriority
    priority: TicketPriority

    category: str | None
    status: TicketStatus
    created_at: datetime


# Input schema for updating ticket status
class TicketStatusUpdate(BaseModel):

    status: TicketStatus


# Input schema for AI prediction
class TicketPredictionRequest(BaseModel):

    subject: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5
    )


# Output schema for AI prediction
class TicketPredictionResponse(BaseModel):

    category: str
    priority: TicketPriority
