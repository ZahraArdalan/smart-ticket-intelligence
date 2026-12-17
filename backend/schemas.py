
from enum import Enum
from datetime import datetime
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    StringConstraints
)


# -------------------------
# Ticket Enums
# -------------------------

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


# -------------------------
# Shared Validation
# -------------------------

SubjectText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=200
    )
]

DescriptionText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=5,
        max_length=5000
    )
]

PasswordText = Annotated[
    str,
    StringConstraints(
        min_length=8,
        max_length=128
    )
]


# -------------------------
# User Schemas
# -------------------------

class UserRegister(BaseModel):
    email: EmailStr
    password: PasswordText


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int | None = None


# -------------------------
# Ticket Schemas
# -------------------------

class TicketCreate(BaseModel):
    subject: SubjectText
    description: DescriptionText
    user_priority: TicketPriority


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


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketPredictionRequest(BaseModel):
    subject: SubjectText
    description: DescriptionText


class TicketPredictionResponse(BaseModel):
    category: str
    priority: TicketPriority




# -------------------------
# Agent Schemas
# -------------------------

class AgentRequest(BaseModel):
    subject: SubjectText
    description: DescriptionText


class AgentResponse(BaseModel):
    response: str

# -------------------------
# Agent Chat Schemas
# -------------------------

class AgentChatRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=3,
            max_length=2000
        )
    ]


class AgentChatResponse(BaseModel):
    response: str
