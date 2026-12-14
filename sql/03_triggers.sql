CREATE OR REPLACE FUNCTION check_lesson_overlap() RETURNS trigger AS $$
DECLARE
  v_group_id integer;
  v_capacity integer;
  v_students integer;
BEGIN
  SELECT gd.group_id INTO v_group_id
  FROM group_discipline gd
  WHERE gd.group_discipline_id = NEW.group_discipline_id;

  IF EXISTS (
    SELECT 1 FROM lesson l
    JOIN group_discipline gd2 ON gd2.group_discipline_id = l.group_discipline_id
    WHERE l.lesson_id <> COALESCE(NEW.lesson_id, 0)
      AND l.lesson_date = NEW.lesson_date
      AND l.start_time < NEW.end_time
      AND NEW.start_time < l.end_time
      AND (
        l.teacher_id = NEW.teacher_id
        OR l.classroom_id = NEW.classroom_id
        OR gd2.group_id = v_group_id
      )
  ) THEN
    RAISE EXCEPTION 'Пересечение занятия по времени';
  END IF;

  SELECT capacity INTO v_capacity FROM classroom WHERE classroom_id = NEW.classroom_id;
  SELECT count(*) INTO v_students FROM student
    WHERE group_id = v_group_id AND study_status = 'studying';

  IF v_capacity < v_students THEN
    RAISE EXCEPTION 'Вместимость аудитории недостаточна для группы';
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_lesson_overlap
BEFORE INSERT OR UPDATE ON lesson
FOR EACH ROW EXECUTE FUNCTION check_lesson_overlap();

CREATE OR REPLACE FUNCTION check_attendance_group() RETURNS trigger AS $$
DECLARE
  v_group_id integer;
  v_student_group integer;
BEGIN
  SELECT gd.group_id INTO v_group_id
  FROM lesson l
  JOIN group_discipline gd ON gd.group_discipline_id = l.group_discipline_id
  WHERE l.lesson_id = NEW.lesson_id;

  SELECT group_id INTO v_student_group FROM student WHERE student_id = NEW.student_id;

  IF v_group_id <> v_student_group THEN
    RAISE EXCEPTION 'Студент не относится к группе занятия';
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_attendance_group
BEFORE INSERT OR UPDATE ON attendance
FOR EACH ROW EXECUTE FUNCTION check_attendance_group();

CREATE OR REPLACE FUNCTION check_assessment_teacher() RETURNS trigger AS $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM teaching_assignment ta
    WHERE ta.teacher_id = NEW.teacher_id
      AND ta.discipline_id = NEW.discipline_id
  ) THEN
    RAISE EXCEPTION 'Преподаватель не назначен на эту дисциплину';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_assessment_teacher
BEFORE INSERT OR UPDATE ON assessment_result
FOR EACH ROW EXECUTE FUNCTION check_assessment_teacher();