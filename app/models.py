from sqlalchemy import (String, Integer, Date, Time, SmallInteger,
                        ForeignKey, Text, UniqueConstraint, CheckConstraint)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date, time
from db import Base

class Faculty(Base):
    __tablename__ = "faculty"
    faculty_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    short_name: Mapped[str | None] = mapped_column(String(50))
    phone: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(254))
    programs: Mapped[list["Program"]] = relationship(back_populates="faculty")

class Program(Base):
    __tablename__ = "program"
    program_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    direction_code: Mapped[str] = mapped_column(String(20), nullable=False)
    profile: Mapped[str | None] = mapped_column(String(200))
    education_level: Mapped[str] = mapped_column(String(50), nullable=False)
    study_duration: Mapped[int] = mapped_column(Integer, nullable=False)
    study_form: Mapped[str] = mapped_column(String(50), nullable=False)
    faculty_id: Mapped[int] = mapped_column(ForeignKey("faculty.faculty_id"))
    faculty: Mapped[Faculty] = relationship(back_populates="programs")
    groups: Mapped[list["StudentGroup"]] = relationship(back_populates="program")

class StudentGroup(Base):
    __tablename__ = "student_group"
    group_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    group_name: Mapped[str] = mapped_column(String(50), nullable=False)
    admission_year: Mapped[int] = mapped_column(Integer, nullable=False)
    course_number: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    academic_year: Mapped[str] = mapped_column(String(9), nullable=False)
    program_id: Mapped[int] = mapped_column(ForeignKey("program.program_id"))
    group_status: Mapped[str] = mapped_column(String(20), default="active")
    program: Mapped[Program] = relationship(back_populates="groups")
    students: Mapped[list["Student"]] = relationship(back_populates="group")

class Student(Base):
    __tablename__ = "student"
    student_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_number: Mapped[str] = mapped_column(String(20), unique=True)
    record_book_number: Mapped[str] = mapped_column(String(20), unique=True)
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[str | None] = mapped_column(String(100))
    birth_date: Mapped[date] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(254))
    address: Mapped[str | None] = mapped_column(Text)
    enrollment_date: Mapped[date] = mapped_column(Date)
    study_status: Mapped[str] = mapped_column(String(20), default="studying")
    group_id: Mapped[int | None] = mapped_column(ForeignKey("student_group.group_id"))
    group: Mapped[StudentGroup | None] = relationship(back_populates="students")

class Teacher(Base):
    __tablename__ = "teacher"
    teacher_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[str | None] = mapped_column(String(100))
    birth_date: Mapped[date | None] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(254))
    academic_degree: Mapped[str | None] = mapped_column(String(100))
    academic_title: Mapped[str | None] = mapped_column(String(100))
    position: Mapped[str | None] = mapped_column(String(100))
    employment_status: Mapped[str] = mapped_column(String(20), default="active")

class Discipline(Base):
    __tablename__ = "discipline"
    discipline_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    discipline_code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    credit_units: Mapped[int] = mapped_column(Integer, default=0)
    total_hours: Mapped[int] = mapped_column(Integer)
    assessment_type: Mapped[str] = mapped_column(String(20))

class GroupDiscipline(Base):
    __tablename__ = "group_discipline"
    group_discipline_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("student_group.group_id"))
    discipline_id: Mapped[int] = mapped_column(ForeignKey("discipline.discipline_id"))
    academic_year: Mapped[str] = mapped_column(String(9))
    semester: Mapped[int] = mapped_column(SmallInteger)
    planned_hours: Mapped[int | None] = mapped_column(Integer)
    group: Mapped[StudentGroup] = relationship()
    discipline: Mapped[Discipline] = relationship()

class TeachingAssignment(Base):
    __tablename__ = "teaching_assignment"
    teaching_assignment_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher.teacher_id"))
    discipline_id: Mapped[int] = mapped_column(ForeignKey("discipline.discipline_id"))
    academic_year: Mapped[str] = mapped_column(String(9))
    semester: Mapped[int] = mapped_column(SmallInteger)
    workload_type: Mapped[str] = mapped_column(String(50))
    teacher: Mapped[Teacher] = relationship()
    discipline: Mapped[Discipline] = relationship()

class Classroom(Base):
    __tablename__ = "classroom"
    classroom_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    building: Mapped[str] = mapped_column(String(50))
    room_number: Mapped[str] = mapped_column(String(20))
    floor: Mapped[int | None] = mapped_column(SmallInteger)
    capacity: Mapped[int] = mapped_column(Integer)
    classroom_type: Mapped[str | None] = mapped_column(String(50))
    equipment: Mapped[str | None] = mapped_column(Text)

class Lesson(Base):
    __tablename__ = "lesson"
    lesson_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lesson_date: Mapped[date] = mapped_column(Date)
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    lesson_type: Mapped[str] = mapped_column(String(16))
    group_discipline_id: Mapped[int] = mapped_column(ForeignKey("group_discipline.group_discipline_id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher.teacher_id"))
    classroom_id: Mapped[int] = mapped_column(ForeignKey("classroom.classroom_id"))
    group_discipline: Mapped[GroupDiscipline] = relationship()
    teacher: Mapped[Teacher] = relationship()
    classroom: Mapped[Classroom] = relationship()

class Attendance(Base):
    __tablename__ = "attendance"
    attendance_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lesson.lesson_id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("student.student_id"))
    attendance_status: Mapped[str] = mapped_column(String(16))
    absence_reason: Mapped[str | None] = mapped_column(String(200))
    record_date: Mapped[date] = mapped_column(Date, default=date.today)
    lesson: Mapped[Lesson] = relationship()
    student: Mapped[Student] = relationship()

class AssessmentResult(Base):
    __tablename__ = "assessment_result"
    assessment_result_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student.student_id"))
    discipline_id: Mapped[int] = mapped_column(ForeignKey("discipline.discipline_id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher.teacher_id"))
    assessment_type: Mapped[str] = mapped_column(String(20))
    assessment_date: Mapped[date] = mapped_column(Date)
    grade: Mapped[int | None] = mapped_column(SmallInteger)
    points: Mapped[int | None] = mapped_column(Integer)
    comment: Mapped[str | None] = mapped_column(Text)
    student: Mapped[Student] = relationship()
    discipline: Mapped[Discipline] = relationship()
    teacher: Mapped[Teacher] = relationship()

class AppUser(Base):
    __tablename__ = "app_user"
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(30))
    account_status: Mapped[str] = mapped_column(String(20), default="active")
    creation_date: Mapped[date] = mapped_column(Date, default=date.today)
    last_login: Mapped[str | None] = mapped_column(String)  # timestamp
    student_id: Mapped[int | None] = mapped_column(ForeignKey("student.student_id"), unique=True)
    student: Mapped[Student | None] = relationship()