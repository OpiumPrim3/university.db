# База данных «Университет»

## 1. Как подключить базу
- Хост: `localhost`
- Порт: `5432`
- Имя базы: `university`
- Пользователь: `postgres`
- Строка подключения: `postgresql://postgres:1111@localhost:5432/university`

## 2. Как создать таблицы
В pgAdmin в базе `university` открыть Query Tool и выполнить SQL-файлы строго по порядку:
1. `sql/01_domains.sql`
2. `sql/02_tables.sql`
3. `sql/03_triggers.sql`
4. `sql/04_seed.sql`

## 3. Как запустить приложение
```bash
cd app
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy psycopg2-binary jinja2 python-multipart psycopg[binary]
uvicorn main:app --reload

# После запуска откройте в браузере http://127.0.0.1:8000