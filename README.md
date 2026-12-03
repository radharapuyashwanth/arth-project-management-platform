# ARTH Project Management Platform

A Jira/Trello-inspired project and task management application built for the ARTH Full Stack Engineer assignment.

## Stack
- Backend: Python, Django, Django REST Framework
- Authentication: JWT using SimpleJWT (access + refresh; refresh-token blacklist on logout)
- Database: MySQL 8
- Frontend: React + Vite + React Router + Axios
- Containerization: Docker and Docker Compose
- Tests: Django REST Framework API tests

## Features
- Registration, login, refresh, logout and protected API endpoints
- Project CRUD and owner-managed membership
- Task CRUD, assignment, search, status/priority filtering and pagination
- Centralized PBAC policy engine implementing all seven mandatory rules
- User-scoped dashboard statistics
- OpenAPI/Swagger documentation at `/api/docs/`
- MySQL-backed migrations, environment configuration and Docker Compose

## Architecture
```text
React (Vite) :5173
     | HTTP + JWT
     v
Django REST Framework :8000
  accounts | projects | tasks | dashboard
     |          |
     +---- centralized authorization/policies.py
     |
     v
MySQL 8 :3306
```

The API layer authenticates the caller, loads the relevant resource and calls `authorize(user, action, resource)` in `authorization/policy_engine.py`. Policy decisions are not based on user roles. The React route guard is only a UX convenience; the backend remains the security boundary.

## Run with Docker (recommended)
1. Install Docker Desktop and start it.
2. Copy `.env.example` to `.env` in the repository root.
3. Change `DJANGO_SECRET_KEY`, `MYSQL_PASSWORD` and `MYSQL_ROOT_PASSWORD` to private values.
4. Run:
   ```bash
   docker compose up --build
   ```
5. Open:
   - React app: http://localhost:5173
   - API root: http://localhost:8000/api/
   - Swagger: http://localhost:8000/api/docs/
   - Django admin: http://localhost:8000/admin/

Compose waits for MySQL health, runs migrations, then starts Django and Vite. To stop: `docker compose down`. To remove the local database volume as well: `docker compose down -v` (this permanently deletes the local DB data).

## Run locally (without Docker)
### 1. MySQL
Create a database and user (example):
```sql
CREATE DATABASE arth_pm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'arth_user'@'localhost' IDENTIFIED BY 'change-this-password';
GRANT ALL PRIVILEGES ON arth_pm.* TO 'arth_user'@'localhost';
FLUSH PRIVILEGES;
```
### 2. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```
Copy the root `.env.example` to `.env`; Django loads that file automatically for local runs. Then:
```bash
python manage.py migrate
python manage.py runserver
```
### 3. Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
For local development, set `VITE_API_BASE_URL=http://localhost:8000/api` in `frontend/.env`.

## API overview
All endpoints are prefixed by `/api/`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `auth/register/` | Create account |
| POST | `auth/login/` | Obtain JWT access/refresh tokens |
| POST | `auth/refresh/` | Refresh access token |
| POST | `auth/logout/` | Blacklist refresh token |
| GET/PATCH | `auth/me/` | Current profile |
| GET/POST | `projects/` | List visible projects / create project |
| GET/PATCH/DELETE | `projects/{id}/` | Project detail/update/delete |
| GET/POST | `projects/{id}/members/` | List/add project members |
| DELETE | `projects/{id}/members/{user_id}/` | Remove member |
| GET/POST | `projects/{id}/tasks/` | List/create tasks in project |
| GET/PATCH/DELETE | `tasks/{id}/` | Task detail/update/delete |
| GET | `dashboard/stats/` | User-scoped summary |

Swagger provides request/response schemas and JWT authorization. Task list supports `search`, `status`, `priority`, `page`, and `page_size` query parameters.

## Database design
- **User**: Django's custom user model; unique email is the login identifier.
- **Project**: owner FK to User.
- **ProjectMember**: join table with unique `(project, user)` constraint.
- **Task**: project FK, creator FK, optional assignee FK, priority/status/due date.

The owner is automatically inserted into ProjectMember when a project is created. Assignees must be members of the task's project. Project deletion cascades to its memberships and tasks.

## Centralized PBAC policies
`backend/authorization/policy_engine.py` is the single public authorization entry point. It dispatches to policy functions in `policies.py` and raises `PermissionDenied` on a denial.

| Required policy | Implemented decision |
|---|---|
| Project visibility | Requester must be a project member |
| Project update | Requester must be project owner |
| Project delete | Requester must be project owner |
| Task creation | Requester must be a project member |
| Task update | Requester must be task creator OR assignee |
| Task delete | Task must be `Todo` AND requester must be project owner |
| Task completion | Task must have assignee AND nonblank title and description |

Completion requirements follow the reference guide's minimum interpretation: title and description are required; an assignee is also mandatory. A task can be created without an assignee or description, but it cannot be completed until the required information is supplied.

## Explicit assumptions / trade-offs
1. Project creator is owner and is automatically a member.
2. Only project owners can add/remove members. Owners cannot remove themselves while owning the project.
3. An assignee must already be a member of the project.
4. Project deletion cascades to project tasks and memberships.
5. Logout blacklists the submitted refresh token. Access tokens are short-lived (15 minutes); clients discard them on logout. An already-issued access token remains valid until expiry, which is a normal limitation of stateless access JWTs.
6. Required task information for completion means a non-empty title and description, plus an assignee.
7. Active project count means all projects the user is a member of; this application has no archived project state.

## Tests
Run backend tests:
```bash
cd backend
python manage.py test
```
Tests cover registration/authentication, project visibility/ownership, member task creation, task update/delete rules and completion validation. Run the tests against a configured MySQL database for parity with production; Django's test runner creates a temporary test database.

## Security notes
- Passwords use Django's password hashers.
- JWT secrets and database credentials come from environment variables.
- `.env` is ignored by Git; `.env.example` contains placeholders only.
- Frontend token storage uses sessionStorage for this assignment's simple SPA flow. For a production deployment, prefer Secure, HttpOnly, SameSite cookies with CSRF protection and HTTPS.
- CORS is restricted by `CORS_ALLOWED_ORIGINS`.

## Learning walkthrough
See [`docs/IMPLEMENTATION_WALKTHROUGH.md`](docs/IMPLEMENTATION_WALKTHROUGH.md) for a beginner-friendly explanation of the folder structure, database relationships, authentication flow, each PBAC rule, an example API request, Docker networking and interview summary.

## Candidate explanation checklist
Be ready to explain: custom user model, relational join table, JWT lifecycle, the difference between authentication and authorization, why PBAC is not RBAC, each policy's resource attributes, serializer validation, API pagination/filtering, dashboard scoping, migrations, Docker networking, and test cases.
