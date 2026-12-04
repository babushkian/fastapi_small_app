from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from .student import Student


student_course = Table(
    "student_course",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id", name="fk_student_course_students_id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id", name="fk_student_course_courses_id"), primary_key=True),
)

lecturer_course = Table(
    "lecturer_course",
    Base.metadata,
    Column("lecturer_id", Integer, ForeignKey("lecturers.id", name="fk_lecturer_course_lecturers_id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id", name="fk_lecturer_course_courses_id"), primary_key=True),
)


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)

    students: Mapped[list[Student]] = relationship(
        "Student",
        secondary=student_course,
        back_populates="courses",
        lazy="raise",
    )

    lecturers: Mapped[list[LecturerModel]] = relationship(
        "LecturerModel",
        secondary=lecturer_course,
        back_populates="courses",
        lazy="raise",
    )
    grades: Mapped[list[GradeModel]] = relationship(
        "GradeModel", lazy="raise", foreign_keys="GradeModel.course_id",
    )

class LecturerModel(Base):
    __tablename__ = "lecturers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    grades: Mapped[list[GradeModel]] = relationship(
        "GradeModel", lazy="raise", foreign_keys="GradeModel.lecturer_id",
    )
    courses: Mapped[list[Course]] = relationship(
        "Course",
        secondary=lecturer_course,
        back_populates="lecturers",
        lazy="raise",
    )

class GradeModel(Base):
    __tablename__ = "grades"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    value: Mapped[int]
    course_id: Mapped[int] = mapped_column(Integer, ForeignKey("courses.id", name="fk_grades_courses_id"))
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"), name="fk_grades_students_id")
    lecturer_id: Mapped[int] = mapped_column(Integer, ForeignKey("lecturers.id"), name="fk_grades_lecturers_id")

    course: Mapped[Course] = relationship(Course, back_populates="grades", lazy="raise", uselist=False)
    student: Mapped[Student] = relationship(
            "Student", back_populates="grades", lazy="raise", uselist=False
    )
    lecturer: Mapped[LecturerModel] = relationship(
        LecturerModel, back_populates="grades", lazy="raise", uselist=False
    )


