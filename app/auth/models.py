from datetime import datetime
from typing import Any
from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sessions: Mapped[list["SessionModel"]] = relationship(
        "SessionModel",
        back_populates="user",
        lazy="raise",
        cascade="all, delete-orphan",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)

    # TODO добавить следующие поля:
    #  требуется смена пароля (например после восстановления пароля)
    #  пользователь одобрен (до одобрения администратора нельзя залогиниться). Можно использовать is_active


class SessionModel(Base):
    __tablename__ = "sessions"
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True
    )
    user: Mapped[UserModel] = relationship(
        "UserModel", back_populates="sessions", lazy="raise"
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    csrf_token: Mapped[str] = mapped_column(String(32), nullable=False)
    flash_messages: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    
    
    __table_args__ = (
        CheckConstraint(expires_at > created_at, name="expires_greater_created_check"),
    )
    
