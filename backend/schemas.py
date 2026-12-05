from enum import Enum
from pydantic import BaseModel, Field


class TicketPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TicketCreate(BaseModel):

    subject: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5
    )

    priority: TicketPriority




class TicketResponse(BaseModel):
    id: int
    subject: str
    description: str
    priority: TicketPriority
    category: str | None
    status: str
