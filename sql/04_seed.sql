INSERT INTO faculty (name, short_name) VALUES ('Факультет ИТ', 'ФИТ');
INSERT INTO program (name, direction_code, education_level, study_duration, study_form, faculty_id) 
VALUES ('Прикладная информатика', '09.03.03', 'Бакалавриат', 4, 'Очная', 1);
INSERT INTO student_group (group_name, admission_year, course_number, academic_year, program_id) 
VALUES ('ПИ-21-1', 2021, 3, '2023/2024', 1);
INSERT INTO student (student_number, record_book_number, last_name, first_name, birth_date, enrollment_date, group_id) 
VALUES ('12345', 'ЗК-12345', 'Иванов', 'Иван', '2003-05-15', '2021-09-01', 1);