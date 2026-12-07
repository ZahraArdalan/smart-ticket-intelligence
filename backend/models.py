
from sqlalchemy import (
    BigInteger,
    String,
    Text,
    DateTime,
    Identity,
    CheckConstraint,
    text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class Ticket(Base):

    __tablename__ = "tickets"

    __table_args__ = (
        CheckConstraint(
            "priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_ticket_priority"
        ),

        CheckConstraint(
            "user_priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_user_priority"
        ),

        CheckConstraint(
            "ai_predicted_priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_ai_predicted_priority"
        ),

        CheckConstraint(
            "status IN ('Open', 'In Progress', 'Resolved', 'Closed')",
            name="check_ticket_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    subject: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    # Final priority determined by AI
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    # Priority selected by the user
    user_priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    # Priority predicted by the ML model
    ai_predicted_priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    category: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'Open'")
    )

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
