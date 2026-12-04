from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from .course import Course, GradeModel




class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    courses: Mapped[list[Course]] = relationship(
        "Course",
        secondary="student_course",
        back_populates="students",
        lazy="selectin",
    )
    grades: Mapped[list[GradeModel]] = relationship(
        "GradeModel", lazy="raise", foreign_keys="GradeModel.student_id",
    )
