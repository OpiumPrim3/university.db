CREATE DOMAIN positive_int AS integer CHECK (VALUE > 0);
CREATE DOMAIN non_negative_int AS integer CHECK (VALUE >= 0);
CREATE DOMAIN email_type AS varchar(254)
  CHECK (VALUE ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$');
CREATE DOMAIN birth_date_type AS date CHECK (VALUE <= CURRENT_DATE);
CREATE DOMAIN grade_type AS smallint CHECK (VALUE BETWEEN 1 AND 5);
CREATE DOMAIN attendance_status_type AS varchar(16)
  CHECK (VALUE IN ('present','absent','late','excused'));
CREATE DOMAIN lesson_type_type AS varchar(16)
  CHECK (VALUE IN ('lecture','practice','lab','seminar','exam','credit'));