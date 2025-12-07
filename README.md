# Notes — SQLAlchemy + FastAPI (basic level)

These notes explain the small demo project in this workspace and give a beginner-friendly introduction to the SQLAlchemy pieces you just created.

**Overview**
- This project is a minimal FastAPI application that uses SQLAlchemy to store `User` rows in a SQLite database file (`test.db`).
- The code is split into small modules so each part is easy to understand and test.

**Project layout (important files)**
- `main.py` — simple runner script that starts the FastAPI app via Uvicorn.
- `app/database.py` — SQLAlchemy `engine`, `SessionLocal`, and `Base` + `init_db()` helper.
- `app/models.py` — SQLAlchemy ORM model definitions (here: `User`).
- `app/schemas.py` — Pydantic schemas for validation/serialization (HTTP request/response shapes).
- `app/crud.py` — plain functions that contain database logic (create and fetch users).
- `app/main.py` — FastAPI app and route definitions. Uses `Depends(get_db)` to provide a DB session to each request.
- `scripts/test_api.py` — simple in-process tests using FastAPI's `TestClient` (no uvicorn required).

**Key SQLAlchemy concepts (plain language)**
- Engine: the low-level connection factory to the database. In this project it is created with `create_engine("sqlite:///./test.db")`.
- Base: `declarative_base()` is a factory used to declare model classes. Model classes inherit from `Base` and map to database tables.
- Model: a Python class (e.g. `class User(Base)`) that defines table columns using `Column(...)`. An instance of the class represents a row.
- Session: a short-lived object (returned by `SessionLocal()`) used to talk to the DB. Add objects to a session, then `commit()` to persist changes.
- create_all: `Base.metadata.create_all(engine)` creates tables that don't yet exist (it won't alter or drop existing tables).

**A short walkthrough of a create + read (what happens in code)**
1. You send POST /users/ with JSON `{"name": "Alice"}`.
2. FastAPI builds a `UserCreate` pydantic model from the JSON.
3. The route depends on `get_db()` which yields a `db` session object.
4. The route calls `crud.create_user(db, user)`.
5. `crud.create_user` constructs `models.User(name=user.name)`, does `db.add(obj)`, `db.commit()` and `db.refresh(obj)` to populate DB-assigned fields like `id`.
6. The route returns the object; FastAPI uses `response_model=schemas.User` to convert it into JSON.

**Common SQLAlchemy code snippets**
- Create a session and add an object:
```py
from app.database import SessionLocal
from app.models import User

db = SessionLocal()
try:
    u = User(name="Alice")
    db.add(u)
    db.commit()
    db.refresh(u)  # loads generated fields (id)
finally:
    db.close()
```

- Query all users:
```py
users = db.query(User).all()
```

- Query with filter and first:
```py
user = db.query(User).filter(User.name == "Alice").first()
```

- Update a row:
```py
user = db.query(User).filter(User.id == 1).first()
if user:
    user.name = "Alice Updated"
    db.commit()
```

- Delete a row:
```py
user = db.query(User).filter(User.id == 2).first()
if user:
    db.delete(user)
    db.commit()
```

**Notes about `create_all` and schema changes**
- `Base.metadata.create_all(engine)` will create tables only if they don't exist.
- It will NOT migrate or alter existing columns. For schema changes in real projects, use a migration tool (Alembic).

**Pydantic / Schemas note**
- In Pydantic v1 we used `class Config: orm_mode = True` to allow returning ORM objects directly from FastAPI routes.
- Pydantic v2 changed the name: `orm_mode` -> `from_attributes`. If you see a warning about `orm_mode`, you can update `app/schemas.py` to:
```py
class User(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}
```

**How to run the app locally**
1. Create and activate a venv (PowerShell):
```powershell
python -m venv .venv; .\\.venv\\Scripts\\Activate.ps1
```
2. Install dependencies:
```powershell
pip install -r requirements.txt
```
3. Start the app (runner `main.py` uses reload):
```powershell
python main.py
```
or without reload:
```powershell
.venv\\Scripts\\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
4. Open `http://127.0.0.1:8000/docs` to interactively try the API.

**How to run the included tests (fast, no server)**
- The `scripts/test_api.py` file uses FastAPI's `TestClient` to run the app in-process. Run it with the venv Python:
```powershell
.venv\\Scripts\\python.exe scripts/test_api.py
```

**Small exercises to practice (3 quick tasks)**
1. Add an `email` column to `app/models.py` (String, unique), update `app/schemas.py` to include `email`, then run `scripts/test_api.py` to create a user with an email.
2. In `scripts/test_api.py`, write a test that asserts the returned list from `GET /users/` contains the created user.
3. Try `engine = create_engine(..., echo=True)` in `app/database.py` and run a small script to watch the SQL statements SQLAlchemy emits.

**Final tips**
- Keep your DB session usage short-lived (open, do work, close). In web apps use dependency injection like `get_db()` to ensure proper closing.
- Use `SQLAlchemy` ORM for convenience; use `text()` or core expressions when you need optimized raw SQL.
- For production, switch SQLite to a server DB (Postgres/MySQL), and add migrations (Alembic).

If you want, I can implement exercise #1 (add `email`) and update `scripts/test_api.py` accordingly — say the word and I'll make the changes.
