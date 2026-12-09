
from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    String,
    Text,
    DateTime,
    Identity,
    CheckConstraint,
    ForeignKey,
    Boolean,
    text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'user'")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    tickets: Mapped[list[Ticket]] = relationship(
        back_populates="user"
    )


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

    user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    subject: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    user_priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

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

    user: Mapped[User | None] = relationship(
        back_populates="tickets"
    )
