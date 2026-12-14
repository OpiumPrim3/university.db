from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Any
from datetime import date, time

from db import get_db
import models

app = FastAPI(title="Университет")
templates = Jinja2Templates(directory="templates")

TRANSLATIONS = {
    # faculty
    "faculty_id": "ID факультета", "name": "Название", "short_name": "Сокращение",
    "phone": "Телефон", "email": "Email",
    # program
    "program_id": "ID программы", "direction_code": "Код направления", "profile": "Профиль",
    "education_level": "Уровень образования", "study_duration": "Срок обучения", 
    "study_form": "Форма обучения", "faculty_id": "Факультет",
    # student_group
    "group_id": "ID группы", "group_name": "Название группы", "admission_year": "Год поступления",
    "course_number": "Курс", "academic_year": "Учебный год", "program_id": "Программа", 
    "group_status": "Статус группы",
    # student
    "student_id": "ID студента", "student_number": "№ билета", "record_book_number": "№ зачётки",
    "last_name": "Фамилия", "first_name": "Имя", "middle_name": "Отчество",
    "birth_date": "Дата рождения", "address": "Адрес", "enrollment_date": "Дата зачисления", 
    "study_status": "Статус", "group_id": "Группа",
    # teacher
    "teacher_id": "ID преподавателя", "academic_degree": "Учёная степень", 
    "academic_title": "Учёное звание", "position": "Должность", "employment_status": "Статус занятости",
    # discipline
    "discipline_id": "ID дисциплины", "discipline_code": "Код дисциплины", 
    "credit_units": "Зачётные единицы", "total_hours": "Трудоёмкость (ч)", "assessment_type": "Форма контроля",
    # group_discipline
    "group_discipline_id": "ID дисциплины группы", "discipline_id": "Дисциплина", 
    "semester": "Семестр", "planned_hours": "Планируемые часы",
    # teaching_assignment
    "teaching_assignment_id": "ID назначения", "teacher_id": "Преподаватель", "workload_type": "Вид нагрузки",
    # classroom
    "classroom_id": "ID аудитории", "building": "Корпус", "room_number": "Номер аудитории",
    "floor": "Этаж", "capacity": "Вместимость", "classroom_type": "Тип аудитории", "equipment": "Оборудование",
    # lesson
    "lesson_id": "ID занятия", "lesson_date": "Дата", "start_time": "Время начала",
    "end_time": "Время окончания", "lesson_type": "Тип занятия", "group_discipline_id": "Дисциплина группы",
    "classroom_id": "Аудитория",
    # attendance
    "attendance_id": "ID посещаемости", "lesson_id": "Занятие", "student_id": "Студент",
    "attendance_status": "Статус посещения", "absence_reason": "Причина отсутствия", "record_date": "Дата внесения",
    # assessment_result
    "assessment_result_id": "ID результата", "assessment_date": "Дата аттестации",
    "grade": "Оценка", "points": "Баллы", "comment": "Комментарий",
    # app_user
    "user_id": "ID пользователя", "login": "Логин", "password_hash": "Хеш пароля",
    "role": "Роль", "account_status": "Статус аккаунта", "creation_date": "Дата создания", "last_login": "Последний вход"
}

ENTITIES: dict[str, dict[str, Any]] = {
    "faculty": dict(model=models.Faculty, pk="faculty_id", title="Факультеты", list_cols=["faculty_id", "name", "short_name", "phone", "email"], form_cols=["name", "short_name", "phone", "email"], fk={}),
    "program": dict(model=models.Program, pk="program_id", title="Образовательные программы", list_cols=["program_id", "name", "direction_code", "profile", "education_level", "study_form", "faculty_id"], form_cols=["name", "direction_code", "profile", "education_level", "study_duration", "study_form", "faculty_id"], fk={"faculty_id": (models.Faculty, "name", "faculty")}),
    "student_group": dict(model=models.StudentGroup, pk="group_id", title="Учебные группы", list_cols=["group_id", "group_name", "admission_year", "course_number", "academic_year", "program_id", "group_status"], form_cols=["group_name", "admission_year", "course_number", "academic_year", "program_id", "group_status"], fk={"program_id": (models.Program, "name", "program")}),
    "student": dict(model=models.Student, pk="student_id", title="Студенты", list_cols=["student_id", "student_number", "record_book_number", "last_name", "first_name", "middle_name", "birth_date", "email", "study_status", "group_id"], form_cols=["student_number", "record_book_number", "last_name", "first_name", "middle_name", "birth_date", "phone", "email", "address", "enrollment_date", "study_status", "group_id"], fk={"group_id": (models.StudentGroup, "group_name", "student_group")}),
    "teacher": dict(model=models.Teacher, pk="teacher_id", title="Преподаватели", list_cols=["teacher_id", "last_name", "first_name", "middle_name", "email", "academic_degree", "position", "employment_status"], form_cols=["last_name", "first_name", "middle_name", "birth_date", "phone", "email", "academic_degree", "academic_title", "position", "employment_status"], fk={}),
    "discipline": dict(model=models.Discipline, pk="discipline_id", title="Дисциплины", list_cols=["discipline_id", "discipline_code", "name", "credit_units", "total_hours", "assessment_type"], form_cols=["discipline_code", "name", "credit_units", "total_hours", "assessment_type"], fk={}),
    "group_discipline": dict(model=models.GroupDiscipline, pk="group_discipline_id", title="Дисциплины групп", list_cols=["group_discipline_id", "group_id", "discipline_id", "academic_year", "semester", "planned_hours"], form_cols=["group_id", "discipline_id", "academic_year", "semester", "planned_hours"], fk={"group_id": (models.StudentGroup, "group_name", "student_group"), "discipline_id": (models.Discipline, "name", "discipline")}),
    "teaching_assignment": dict(model=models.TeachingAssignment, pk="teaching_assignment_id", title="Назначения преподавателей", list_cols=["teaching_assignment_id", "teacher_id", "discipline_id", "academic_year", "semester", "workload_type"], form_cols=["teacher_id", "discipline_id", "academic_year", "semester", "workload_type"], fk={"teacher_id": (models.Teacher, "last_name", "teacher"), "discipline_id": (models.Discipline, "name", "discipline")}),
    "classroom": dict(model=models.Classroom, pk="classroom_id", title="Аудитории", list_cols=["classroom_id", "building", "room_number", "floor", "capacity", "classroom_type"], form_cols=["building", "room_number", "floor", "capacity", "classroom_type", "equipment"], fk={}),
    "lesson": dict(model=models.Lesson, pk="lesson_id", title="Занятия", list_cols=["lesson_id", "lesson_date", "start_time", "end_time", "lesson_type", "group_discipline_id", "teacher_id", "classroom_id"], form_cols=["lesson_date", "start_time", "end_time", "lesson_type", "group_discipline_id", "teacher_id", "classroom_id"], fk={"group_discipline_id": (models.GroupDiscipline, "group_discipline_id", "group_discipline"), "teacher_id": (models.Teacher, "last_name", "teacher"), "classroom_id": (models.Classroom, "room_number", "classroom")}),
    "attendance": dict(model=models.Attendance, pk="attendance_id", title="Посещаемость", list_cols=["attendance_id", "lesson_id", "student_id", "attendance_status", "absence_reason", "record_date"], form_cols=["lesson_id", "student_id", "attendance_status", "absence_reason", "record_date"], fk={"lesson_id": (models.Lesson, "lesson_id", "lesson"), "student_id": (models.Student, "last_name", "student")}),
    "assessment_result": dict(model=models.AssessmentResult, pk="assessment_result_id", title="Результаты аттестации", list_cols=["assessment_result_id", "student_id", "discipline_id", "teacher_id", "assessment_type", "assessment_date", "grade", "points"], form_cols=["student_id", "discipline_id", "teacher_id", "assessment_type", "assessment_date", "grade", "points", "comment"], fk={"student_id": (models.Student, "last_name", "student"), "discipline_id": (models.Discipline, "name", "discipline"), "teacher_id": (models.Teacher, "last_name", "teacher")}),
    "app_user": dict(model=models.AppUser, pk="user_id", title="Пользователи системы", list_cols=["user_id", "login", "role", "account_status", "creation_date", "last_login", "student_id"], form_cols=["login", "password_hash", "role", "account_status", "student_id"], fk={"student_id": (models.Student, "last_name", "student")}),
}

def to_python(col_name: str, value: str):
    if value is None or value == "":
        return None
    if col_name in ("birth_date", "enrollment_date", "assessment_date", "record_date"):
        return date.fromisoformat(value)
    if col_name in ("start_time", "end_time"):
        return time.fromisoformat(value)
    if col_name.endswith("_id") or col_name in ("credit_units", "total_hours", "planned_hours", "course_number", "semester", "grade", "points", "capacity", "floor", "admission_year", "study_duration"):
        return int(value)
    return value

def fk_label(meta: dict, row):
    out = {}
    for col, (fk_model, fk_name, fk_prefix) in meta["fk"].items():
        fk_id = getattr(row, col)
        obj = None
        if fk_id is not None:
            rel = meta["model"].__mapper__.relationships
            for r in rel:
                if r.key in col.replace("_id", "") or r.local_columns & {getattr(meta["model"], col)}:
                    obj = getattr(row, r.key, None)
                    break
        out[col] = getattr(obj, fk_name, fk_id) if obj else fk_id
    return out

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"entities": ENTITIES})

@app.get("/{entity}", response_class=HTMLResponse)
def list_entity(entity: str, request: Request, db: Session = Depends(get_db)):
    if entity not in ENTITIES:
        raise HTTPException(404)
    meta = ENTITIES[entity]
    rows = db.query(meta["model"]).order_by(getattr(meta["model"], meta["pk"])).all()
    labels = {row: fk_label(meta, row) for row in rows} if meta["fk"] else {}
    return templates.TemplateResponse(request=request, name="list.html", context={"entity": entity, "meta": meta, "rows": rows, "fk_labels": labels, "t": TRANSLATIONS})

@app.get("/{entity}/new", response_class=HTMLResponse)
def form_new(entity: str, request: Request, db: Session = Depends(get_db)):
    return _render_form(request, db, entity, obj=None)

@app.get("/{entity}/{pk}/edit", response_class=HTMLResponse)
def form_edit(entity: str, pk: int, request: Request, db: Session = Depends(get_db)):
    meta = ENTITIES[entity]
    obj = db.get(meta["model"], pk)
    if not obj:
        raise HTTPException(404)
    return _render_form(request, db, entity, obj=obj)

def _render_form(request, db, entity, obj):
    if entity not in ENTITIES:
        raise HTTPException(404)
    meta = ENTITIES[entity]
    fk_options = {}
    for col, (fk_model, fk_name, _) in meta["fk"].items():
        items = db.query(fk_model).all()
        fk_options[col] = [(getattr(i, fk_model.__mapper__.primary_key[0].name), getattr(i, fk_name)) for i in items]
    return templates.TemplateResponse(request=request, name="form.html", context={"entity": entity, "meta": meta, "obj": obj, "fk_options": fk_options, "error": None, "t": TRANSLATIONS})

@app.post("/{entity}/new")
async def create_entity(entity: str, request: Request, db: Session = Depends(get_db)):
    return await _save(request, db, entity, pk=None)

@app.post("/{entity}/{pk}/edit")
async def update_entity(entity: str, pk: int, request: Request, db: Session = Depends(get_db)):
    return await _save(request, db, entity, pk=pk)

async def _save(request: Request, db: Session, entity: str, pk: int | None):
    meta = ENTITIES[entity]
    form = await request.form()
    data = {}
    for col in meta["form_cols"]:
        try:
            data[col] = to_python(col, form.get(col))
        except Exception:
            data[col] = form.get(col)

    try:
        if pk is None:
            obj = meta["model"](**data)
            db.add(obj)
        else:
            obj = db.get(meta["model"], pk)
            for k, v in data.items():
                setattr(obj, k, v)
        db.commit()
        return RedirectResponse(url=f"/{entity}", status_code=303)
    except IntegrityError as e:
        db.rollback()
        fk_options = {}
        for col, (fk_model, fk_name, _) in meta["fk"].items():
            items = db.query(fk_model).all()
            fk_options[col] = [(getattr(i, fk_model.__mapper__.primary_key[0].name), getattr(i, fk_name)) for i in items]
        return templates.TemplateResponse(request=request, name="form.html", context={"entity": entity, "meta": meta, "obj": type("X", (), data)(), "fk_options": fk_options, "error": str(e.orig), "t": TRANSLATIONS}, status_code=400)
    except Exception as e:
        db.rollback()
        raise HTTPException(400, detail=str(e))