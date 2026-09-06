# Simple RBAC + Custom Authentication V1

A beginner-friendly FastAPI project for understanding custom authentication and role-based access control (RBAC). It demonstrates registering users, hashing passwords, issuing JWT access tokens, and protecting routes with basic User and Admin roles. This is a learning project, not a production-ready authentication service.

## Tech stack

- **FastAPI** and **Uvicorn** — API framework and development server
- **PostgreSQL 17** — database, run through Docker Compose
- **SQLAlchemy** and **psycopg2-binary** — ORM and PostgreSQL driver
- **Pydantic** and **email-validator** — request validation
- **argon2-cffi** — Argon2 password hashing and verification
- **PyJWT** — JWT access-token creation and validation
- **python-dotenv** — loading configuration from `.env`

## Implemented features

- SQLAlchemy `User` model with a unique username and email, password hash, and role
- Registration with duplicate username/email checks and the default `user` role
- Email/password login returning a signed access token with an expiration time
- Manual `Authorization: Bearer <access_token>` header handling
- `get_current_user` dependency that decodes the JWT and returns its claims
- `require_admin` dependency for admin-only access
- Admin routes to list users, change roles, and delete users

| Method | Endpoint | Access / purpose |
| --- | --- | --- |
| GET | `/` | Public welcome message |
| POST | `/auth/register` | Register with `username`, `email`, and `password` |
| POST | `/auth/login` | Log in with `email` and `password` |
| GET | `/auth/me` | Authenticated user's token claims |
| GET | `/auth/admin` | Admin welcome message |
| GET | `/admin/` | Admin dashboard message |
| GET | `/admin/users` | Admin: list users without password hashes |
| PATCH | `/admin/users/{user_id}/role` | Admin: set `role` to `user` or `admin` |
| DELETE | `/admin/users/{user_id}` | Admin: delete a user |

## Project structure

```text
C2_Simple_RBAC/
├── app/
│   ├── config.py           # Environment configuration
│   ├── database.py         # Database engine and sessions
│   ├── dependencies.py     # Authentication and admin checks
│   ├── main.py             # App, table creation, and router registration
│   ├── models.py           # SQLAlchemy User model
│   ├── schemas.py          # Request and response schemas
│   ├── security.py         # Argon2 hashing and JWT helpers
│   └── routes/
│       ├── __init__.py
│       ├── admin.py        # Admin endpoints
│       └── auth.py         # Registration, login, and protected endpoints
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

Create `.env` and `.venv/` locally; both are ignored by Git.

## Local setup

Prerequisites: Python with `venv` and `pip`, plus Docker with Docker Compose. Run the commands below from the project root. The API runs locally; Docker Compose runs PostgreSQL only.

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the environment

Create a `.env` file in the project root using this template. Angle-bracket values are placeholders to replace locally, not working credentials.

```dotenv
DATABASE_URL=postgresql+psycopg2://<database-user>:<database-password>@localhost:5432/<database-name>
SECRET_KEY=<your-generated-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

`DATABASE_URL` and `SECRET_KEY` must be supplied. `ALGORITHM` and `ACCESS_TOKEN_EXPIRE_MINUTES` default to `HS256` and `30` if omitted. Use a positive integer for the token lifetime.

Match the database user, password, and database name to the PostgreSQL environment settings in `docker-compose.yml`. Those settings are defined directly in Compose; they are not populated from the application's `.env`. URL-encode special characters in database credentials when constructing `DATABASE_URL`.

Generate a local signing secret with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep `.env` and all real credentials out of Git.

### 4. Start PostgreSQL

```bash
docker compose -f docker-compose.yml up -d
docker compose -f docker-compose.yml logs postgres
```

Wait until PostgreSQL is ready to accept connections. Compose publishes port `5432` and stores database data in the `postgres_data` named volume.

### 5. Start FastAPI

```bash
uvicorn app.main:app --reload
```

The application creates missing database tables through SQLAlchemy when the app module loads, so PostgreSQL must already be available.

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Authentication and RBAC flow

1. Send a JSON registration request to `/auth/register`. The password is hashed with Argon2 before storage, and the new account receives the `user` role.
2. Send a JSON login request to `/auth/login`. Successful verification returns `access_token` and `token_type`.
3. Copy the token and send `Authorization: Bearer <access_token>` with protected requests. In Swagger UI, enter the full value in the endpoint's `authorization` header field; the active implementation uses a manual header dependency.
4. `get_current_user` validates the token and returns its `user_id`, `role`, and `exp` claims. `/auth/me` returns those claims rather than a database user profile.
5. `require_admin` checks the token's role and returns 403 for non-admin users. User accounts can access `/auth/me`; Admin accounts can also access admin routes.

There is no automatic first-admin creation. To try admin features, manually set a registered account's database role to `admin`, then log in again to obtain a token with that role. Subsequent role updates can use the admin endpoint with `{"role": "user"}` or `{"role": "admin"}`.

## V1 scope and limitations

- Authorization uses the role stored in the JWT without looking up the current database user. Existing tokens remain usable after account deletion or role changes until they expire.
- Configuration validation, input constraints, and database error handling are basic. Registration and login do not guarantee session cleanup on every error path.
- Table creation uses `create_all()`; it does not migrate existing schemas.
- This backend intentionally has no refresh tokens, token revocation, Redis, Alembic, Pytest suite, complex permissions, or frontend token-storage implementation.
