# Implementation Walkthrough — Learn the ARTH Project

This guide explains the project in the order you should learn and present it. Read it together with the source code.

## 1. What the application does

It is a project workspace. A person registers and signs in, creates a project, invites other registered users, creates tasks inside the project, assigns tasks to project members, tracks status and priority, and sees summary statistics.

The browser application is React. React does not connect directly to MySQL. React sends HTTP requests to Django REST Framework. Django validates the request, checks authentication, checks PBAC authorization, reads/writes MySQL through Django's ORM, and returns JSON.

## 2. Understand the folders

### Backend

- `config/`: Django settings, URL routing and WSGI entry point.
- `accounts/`: custom user model, registration, JWT login/refresh/logout and current-user API.
- `projects/`: project and membership models, serializers and APIs.
- `tasks/`: task model, serializer validation, task APIs and tests.
- `authorization/`: the centralized PBAC decision engine and policy predicates.
- `dashboard/`: user-scoped dashboard statistics.
- `core/`: common API exception handling.
- `*/migrations/`: database schema history. Migrations let Django create/update tables consistently.

### Frontend

- `src/api.js`: Axios instance that adds the JWT access token and attempts access-token refresh after a 401 response.
- `src/context/AuthContext.jsx`: shared login state and login/register/logout methods.
- `src/components/ProtectedRoute.jsx`: redirects unauthenticated browser users to login.
- `src/components/Layout.jsx`: sidebar, navigation and logout.
- `src/pages/`: login, registration, dashboard, project list, project details and task details.
- `src/styles.css`: responsive styles.

## 3. Database design

The main relationships are:

```text
User 1 ----- many Project (as owner)
User many ----- many Project (through ProjectMember)
Project 1 ----- many Task
User 1 ----- many Task (as creator)
User 1 ----- many Task (as optional assignee)
```

`ProjectMember` is a join table. It resolves the many-to-many relationship between users and projects and has a unique constraint on `(project, user)`, preventing duplicate memberships.

When a project is created, the creator is saved as `owner` and also receives a `ProjectMember` row. This makes the owner a member, which satisfies the member-only project visibility policy.

Tasks belong to one project, record the creator, and can optionally reference an assignee. The assignee must already be a member of that project. Deleting a project cascades to its membership rows and tasks.

## 4. Authentication: registration to protected API

1. React registration sends `name`, `email` and `password` to `POST /api/auth/register/`.
2. `RegisterSerializer` validates the input and Django's user manager hashes the password using `set_password`. The raw password is never stored.
3. Login sends email and password to `POST /api/auth/login/`.
4. SimpleJWT verifies the password and returns an access token and refresh token.
5. React stores the tokens in `sessionStorage` for this assignment and sends `Authorization: Bearer <access-token>` on protected calls.
6. `JWTAuthentication` validates the signature and expiry and identifies the user before the view runs.
7. Logout posts the refresh token to `/api/auth/logout/`, where SimpleJWT blacklists it. The React client also clears its local session.

Authentication answers: **Who is making this request?** Authorization answers: **May that authenticated person perform this action on this resource?** They are different checks.

## 5. PBAC — the most important assignment requirement

The public entry point is:

```python
authorize(user, action, resource)
```

It is in `backend/authorization/policy_engine.py`. It looks up the policy function in `POLICIES`, evaluates it and raises `PermissionDenied` when the result is false. The views call this central function. Ownership, membership, creator, assignee and status rules are kept in `policies.py`, not copied into each endpoint.

### The seven required policies

1. **Project visibility** — `project_visibility`: requester must have a `ProjectMember` row for the project.
2. **Project update** — `project_update`: requester ID must equal `project.owner_id`.
3. **Project delete** — `project_delete`: requester ID must equal `project.owner_id`.
4. **Task creation** — `task_creation`: requester must be a member of the project.
5. **Task update** — `task_update`: requester must be the task creator or the current assignee.
6. **Task delete** — `task_delete`: task status must be `Todo` AND requester must be the project owner.
7. **Task completion** — `task_completion`: task must have an assignee and non-empty title and description.

The task serializer evaluates the completion policy against the proposed final values before saving. That matters: a user may submit the description and Completed status together, and the policy checks the final proposed task rather than stale database values.

This is PBAC, not RBAC. The decision is based on the user, action, resource and resource attributes. There is no permission matrix such as Admin/Manager/Employee controlling these rules.

## 6. Example request flow: create a task

1. React submits the task form to `POST /api/projects/12/tasks/` with the JWT header.
2. Django authenticates the token.
3. `ProjectTaskListCreateView.post` loads project 12.
4. It calls `authorize(request.user, TASK_CREATE, project)`.
5. The PBAC engine checks whether the user belongs to project 12.
6. If denied, Django returns HTTP 403 and no task is created.
7. If allowed, `TaskSerializer` validates title, priority, date and optional assignee. It also verifies that the assignee belongs to the same project.
8. The serializer saves the task with the authenticated user as `created_by`.
9. Django ORM writes the row to MySQL and the API returns JSON with HTTP 201.

## 7. Main API groups

- Authentication: `/api/auth/register/`, `/login/`, `/refresh/`, `/logout/`, `/me/`
- Projects: `/api/projects/` and `/api/projects/{id}/`
- Membership: `/api/projects/{id}/members/` and `/api/projects/{id}/members/{user_id}/`
- Project tasks: `/api/projects/{id}/tasks/`
- Task detail: `/api/tasks/{id}/`
- Dashboard: `/api/dashboard/stats/`
- Swagger/OpenAPI: `/api/docs/`

Task list query parameters: `search`, `status`, `priority`, `page`, `page_size`.

## 8. Dashboard calculations

The dashboard starts with projects where the current user is a member. It calculates task counts only from those projects. This is important: dashboard statistics must not leak counts from projects the user cannot view.

`active_projects` currently means all projects visible to the user because the model has no archived/closed state. This assumption is documented in the README.

## 9. Docker and environment variables

Docker Compose starts three services:

- `db`: MySQL 8.4 and a persistent named volume.
- `backend`: Django API. It waits for the database health check, applies migrations, then starts Gunicorn.
- `frontend`: Vite development server.

Inside Docker, Django connects to MySQL using hostname `db`, not `localhost`. `localhost` inside the backend container would mean the backend container itself. This is a common Docker networking point to understand.

Secrets and connection values are read from `.env`. `.env.example` contains placeholder names, not real credentials. Never commit a real `.env` file.

## 10. Tests and what they prove

Run `python manage.py test` inside `backend/` after installing dependencies and configuring MySQL. Tests cover registration/login, anonymous access denial, project visibility, project owner-only update/delete, member-only task creation, creator/assignee task updates, owner-only Todo deletion, and completion validation.

A 200/201 response demonstrates an allowed path. A 401 demonstrates missing/invalid authentication. A 403 demonstrates an authenticated user was denied by authorization. A 400 generally indicates invalid input.

## 11. Suggested learning order

1. Open `accounts/models.py` and understand the custom User model.
2. Open `projects/models.py` and `tasks/models.py` and draw the relationships.
3. Read `accounts/serializers.py` and understand how registration hashes passwords.
4. Read `accounts/views.py` and `accounts/urls.py` to follow authentication endpoints.
5. Read `authorization/policies.py` and `policy_engine.py` until you can explain all seven policies without looking.
6. Follow one project request through `projects/views.py` and `projects/serializers.py`.
7. Follow one task request through `tasks/views.py`, `tasks/serializers.py` and PBAC.
8. Open `frontend/src/api.js`, `AuthContext.jsx` and one page to understand React-to-Django communication.
9. Read `docker-compose.yml` and explain how the three containers communicate.
10. Run the tests and manually exercise the policies using two or three different user accounts.

## 12. A concise interview explanation

“I built a project and task management platform using Django REST Framework, React and MySQL. Django exposes REST APIs and uses JWT for authentication. The database has users, projects, a project-membership join table and tasks. The central authorization engine implements PBAC using the requester, action and resource attributes. It enforces the seven required policies for project visibility/ownership and task creation, update, deletion and completion. React consumes the APIs through Axios, and Docker Compose runs the frontend, backend and MySQL services. I included API tests for authentication and positive/negative authorization cases.”

## 13. Important verification note

The source files have been syntax-checked, and the archive has been checked for integrity. The environment used to prepare this archive did not have network access to install Django/Node dependencies and did not have Docker/MySQL available, so the full Django test suite, frontend production build and Docker end-to-end run have **not** been executed here. Run the commands in the README on your computer before submitting to ARTH, and fix any environment-specific issues that appear.
