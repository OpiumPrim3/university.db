CREATE TABLE faculty (
  faculty_id     serial PRIMARY KEY,
  name           varchar(200) NOT NULL,
  short_name     varchar(50),
  phone          varchar(30),
  email          email_type
);

CREATE TABLE program (
  program_id       serial PRIMARY KEY,
  name             varchar(200) NOT NULL,
  direction_code   varchar(20)  NOT NULL,
  profile          varchar(200),
  education_level  varchar(50)  NOT NULL,
  study_duration   positive_int NOT NULL,
  study_form       varchar(50)  NOT NULL,
  faculty_id       integer      NOT NULL REFERENCES faculty(faculty_id)
);

CREATE TABLE student_group (
  group_id        serial PRIMARY KEY,
  group_name      varchar(50) NOT NULL,
  admission_year  integer     NOT NULL,
  course_number   smallint    NOT NULL CHECK (course_number BETWEEN 1 AND 6),
  academic_year   varchar(9)  NOT NULL,
  program_id      integer     NOT NULL REFERENCES program(program_id),
  group_status    varchar(20) NOT NULL DEFAULT 'active'
);

CREATE TABLE student (
  student_id         serial PRIMARY KEY,
  student_number     varchar(20) NOT NULL UNIQUE,
  record_book_number varchar(20) NOT NULL UNIQUE,
  last_name          varchar(100) NOT NULL,
  first_name         varchar(100) NOT NULL,
  middle_name        varchar(100),
  birth_date         birth_date_type NOT NULL,
  phone              varchar(30),
  email              email_type,
  address            text,
  enrollment_date    date NOT NULL,
  study_status       varchar(20) NOT NULL DEFAULT 'studying',
  group_id           integer REFERENCES student_group(group_id)
);

CREATE TABLE teacher (
  teacher_id        serial PRIMARY KEY,
  last_name         varchar(100) NOT NULL,
  first_name        varchar(100) NOT NULL,
  middle_name       varchar(100),
  birth_date        birth_date_type,
  phone             varchar(30),
  email             email_type,
  academic_degree   varchar(100),
  academic_title    varchar(100),
  position          varchar(100),
  employment_status varchar(20) NOT NULL DEFAULT 'active'
);

CREATE TABLE discipline (
  discipline_id  serial PRIMARY KEY,
  discipline_code varchar(20) NOT NULL UNIQUE,
  name           varchar(200) NOT NULL,
  credit_units   non_negative_int NOT NULL,
  total_hours    positive_int     NOT NULL,
  assessment_type varchar(20) NOT NULL
);

CREATE TABLE group_discipline (
  group_discipline_id serial PRIMARY KEY,
  group_id            integer NOT NULL REFERENCES student_group(group_id),
  discipline_id       integer NOT NULL REFERENCES discipline(discipline_id),
  academic_year       varchar(9) NOT NULL,
  semester            smallint NOT NULL CHECK (semester IN (1,2)),
  planned_hours       positive_int,
  UNIQUE (group_id, discipline_id, academic_year, semester)
);

CREATE TABLE teaching_assignment (
  teaching_assignment_id serial PRIMARY KEY,
  teacher_id             integer NOT NULL REFERENCES teacher(teacher_id),
  discipline_id          integer NOT NULL REFERENCES discipline(discipline_id),
  academic_year          varchar(9) NOT NULL,
  semester               smallint NOT NULL CHECK (semester IN (1,2)),
  workload_type          varchar(50) NOT NULL,
  UNIQUE (teacher_id, discipline_id, academic_year, semester)
);

CREATE TABLE classroom (
  classroom_id   serial PRIMARY KEY,
  building       varchar(50) NOT NULL,
  room_number    varchar(20) NOT NULL,
  floor          smallint,
  capacity       positive_int NOT NULL,
  classroom_type varchar(50),
  equipment      text,
  UNIQUE (building, room_number)
);

CREATE TABLE lesson (
  lesson_id           serial PRIMARY KEY,
  lesson_date         date NOT NULL,
  start_time          time NOT NULL,
  end_time            time NOT NULL,
  lesson_type         lesson_type_type NOT NULL,
  group_discipline_id integer NOT NULL REFERENCES group_discipline(group_discipline_id),
  teacher_id          integer NOT NULL REFERENCES teacher(teacher_id),
  classroom_id        integer NOT NULL REFERENCES classroom(classroom_id),
  CHECK (end_time > start_time)
);

CREATE TABLE attendance (
  attendance_id    serial PRIMARY KEY,
  lesson_id        integer NOT NULL REFERENCES lesson(lesson_id),
  student_id       integer NOT NULL REFERENCES student(student_id),
  attendance_status attendance_status_type NOT NULL,
  absence_reason   varchar(200),
  record_date      date NOT NULL DEFAULT CURRENT_DATE,
  UNIQUE (lesson_id, student_id)
);

CREATE TABLE assessment_result (
  assessment_result_id serial PRIMARY KEY,
  student_id           integer NOT NULL REFERENCES student(student_id),
  discipline_id        integer NOT NULL REFERENCES discipline(discipline_id),
  teacher_id           integer NOT NULL REFERENCES teacher(teacher_id),
  assessment_type      varchar(20) NOT NULL,
  assessment_date      date NOT NULL,
  grade                grade_type,
  points               non_negative_int,
  comment              text
);

CREATE TABLE app_user (
  user_id        serial PRIMARY KEY,
  login          varchar(50) NOT NULL UNIQUE,
  password_hash  text NOT NULL,
  role           varchar(30) NOT NULL,
  account_status varchar(20) NOT NULL DEFAULT 'active',
  creation_date  date NOT NULL DEFAULT CURRENT_DATE,
  last_login     timestamp,
  student_id     integer UNIQUE REFERENCES student(student_id)
);