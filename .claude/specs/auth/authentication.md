# Session-Based User Authentication

## Problem statement

The Blog API exposes public read endpoints and documents API key auth in OpenAPI, but **no user authentication is enforced**. Posts already reference `django.contrib.auth.models.User` as `author`, yet clients cannot register, sign in, or act as a specific user through the API.

We need **session-based, user-centric authentication** so clients can identify themselves, maintain a logged-in session across requests, and (in later phases) protect write operations and author-scoped resources.

## Goals

| Goal | Description |
|------|-------------|
| **User-based** | Identity is a Django `User` (username + password); sessions tie requests to that user. |
| **Session-based** | After login, the server issues a session (cookie); subsequent requests are authenticated via `request.user`. |
| **Clean & simple** | Prefer Django’s built-in auth stack (`authenticate`, `login`, `logout`, `UserCreationForm` or thin wrappers) over custom token stores or heavy frameworks in v1. |
| **Scalable foundation** | Design endpoints and helpers so JWT, API keys, or social auth can be added later without rewriting core flows. |

## Current context

- `django.contrib.auth`, `sessions`, and `AuthenticationMiddleware` are already enabled in `mysite/settings.py`.
- Blog `Post.author` uses `settings.AUTH_USER_MODEL` (default `User`).
- An `auth` app exists under `mysite/auth/` (views/models are empty; app is **not** in `INSTALLED_APPS`).
- OpenAPI (`apis/openapi.yaml`) describes `X-API-Key` auth for documentation only; it is **not** enforced on views.
- Public blog endpoints: `GET /blog/`, `GET /blog/{id}/` remain **unauthenticated** in v1.

## User stories

| ID | Story |
|----|--------|
| US-1 | As a **new visitor**, I want to **register** with a username and password so that I can have my own account. |
| US-2 | As a **registered user**, I want to **log in** so that the API recognizes me on later requests. |
| US-3 | As a **logged-in user**, I want to **see my profile** so that I can confirm which account is active. |
| US-4 | As a **logged-in user**, I want to **log out** so that my session cannot be reused on this device. |
| US-5 | As an **API client** (e.g. SPA on `localhost:4000`), I want **session cookies to work with CORS** so that I can call auth endpoints from the browser. |

## Scope

### In scope (v1)

- Register, login, logout, and “current user” (me) JSON endpoints under a dedicated URL prefix (e.g. `/auth/`).
- Server-side session creation and destruction using Django’s session framework.
- JSON request/response bodies; consistent error shapes for validation and auth failures.
- Tests driven by this spec (happy path, validation, permission, edge cases).
- Register the auth app in `INSTALLED_APPS` and wire URLs at project root.

### Out of scope (v1)

- API key enforcement (`X-API-Key`) — remains documentation-only until a separate spec.
- Email verification, password reset, OAuth, 2FA.
- JWT or refresh tokens.
- Protecting blog read endpoints (stay public).
- Post CRUD or “only author can edit” (follow-up feature; depends on this auth).
- Custom user model (`AbstractUser`); use default `User` unless project-wide migration is planned.

## API contract (v1)

Base path: `/auth/` (prefix may be adjusted; keep stable once published).

All endpoints accept and return `application/json` unless noted.

### `POST /auth/register/`

Create a new user and establish a session (auto-login after successful registration).

**Request body**

| Field | Type | Required | Rules |
|-------|------|----------|--------|
| `username` | string | yes | Unique; Django username rules |
| `password` | string | yes | Passes `AUTH_PASSWORD_VALIDATORS` |
| `password_confirm` | string | yes | Must match `password` |

**Responses**

| Status | Meaning |
|--------|---------|
| `201` | User created; session started; body includes user summary (see UserOut). |
| `400` | Validation error (duplicate username, weak password, mismatch, missing fields). |

### `POST /auth/login/`

Authenticate and start a session.

**Request body**

| Field | Type | Required |
|-------|------|----------|
| `username` | string | yes |
| `password` | string | yes |

**Responses**

| Status | Meaning |
|--------|---------|
| `200` | Success; body includes user summary. |
| `401` | Invalid credentials (generic message; do not reveal whether username exists). |

### `POST /auth/logout/`

End the current session.

**Responses**

| Status | Meaning |
|--------|---------|
| `204` | Logged out (no body), including when already anonymous (idempotent). |
| `403` | Optional: only if spec later requires login to logout; v1 may treat anonymous logout as `204`. |

### `GET /auth/me/`

Return the authenticated user.

**Responses**

| Status | Meaning |
|--------|---------|
| `200` | Body is UserOut for `request.user`. |
| `401` | Not authenticated. |

### UserOut (response shape)

| Field | Type | Notes |
|-------|------|--------|
| `id` | integer | User primary key |
| `username` | string | |
| `is_authenticated` | boolean | Always `true` in success payloads |

Do not expose password hashes or other sensitive fields.

### Error body (validation / client errors)

Use a consistent JSON object, e.g.:

```json
{
  "errors": {
    "username": ["A user with that username already exists."],
    "password": ["This password is too short."]
  }
}
```

For `401` on login, a single non-field error is acceptable:

```json
{ "detail": "Invalid username or password." }
```

## Acceptance criteria (EARS)

### Registration

- WHEN a client sends valid `username`, `password`, and matching `password_confirm` THEN the system SHALL create a `User`, start a session, and respond with `201` and UserOut.
- WHEN `username` is already taken THEN the system SHALL respond with `400` and SHALL NOT create a user.
- WHEN `password` fails Django password validation THEN the system SHALL respond with `400` with field-level errors.
- WHEN `password` and `password_confirm` differ THEN the system SHALL respond with `400`.

### Login

- WHEN a client sends valid credentials THEN the system SHALL set `request.user` to that user, persist a session, and respond with `200` and UserOut.
- WHEN credentials are invalid THEN the system SHALL respond with `401` and SHALL NOT create a session.
- IF the user is already logged in and logs in again THEN the system SHALL replace or refresh the session for the new credentials (standard `login()` behavior).

### Logout

- WHEN an authenticated client calls logout THEN the system SHALL clear the session and respond with `204`.
- WHEN logout is called without a session THEN the system SHALL respond with `204` (idempotent).

### Current user

- WHEN an authenticated client requests `/auth/me/` THEN the system SHALL return `200` and UserOut.
- IF the client is not authenticated THEN the system SHALL respond with `401` for `/auth/me/`.

### Sessions & security

- WHERE a session is created the system SHALL set the session cookie with Django defaults (`SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE` as configured).
- WHERE login or registration succeeds the system SHALL NOT return the password in any response.
- WHERE login fails the system SHALL use the same error message for unknown user and wrong password.

### CORS / browser clients

- WHERE the frontend origin is listed in `CORS_ALLOWED_ORIGINS` the system SHALL allow credentialed cross-origin requests (`Access-Control-Allow-Credentials`) for auth endpoints so session cookies work from the SPA.
- Clients that use cookies SHALL send requests with credentials (e.g. `fetch(..., { credentials: 'include' })`).

### Blog API (unchanged in v1)

- WHERE a client calls `GET /blog/` or `GET /blog/{id}/` without a session THEN the system SHALL continue to return public post data (no auth required).

## Non-functional requirements

| Category | Requirement |
|----------|-------------|
| **Simplicity** | Use `django.contrib.auth` views/forms or minimal function-based views; avoid introducing DRF solely for auth unless the rest of the project standardizes on DRF. |
| **Consistency** | Match existing blog patterns: typed schemas (e.g. Pydantic) for input/output where the blog app already uses them. |
| **Security** | Passwords hashed via Django’s default hasher; CSRF: document whether v1 uses `@csrf_exempt` for JSON API + explicit token later, or CSRF token for session POSTs from the SPA. |
| **Testability** | Every acceptance criterion above SHALL have at least one automated test. |
| **Documentation** | After implementation, update OpenAPI with a `cookieAuth` or `sessionAuth` scheme for auth routes; keep `ApiKeyAuth` as optional/future on blog routes. |

## Technical constraints

- **App naming**: The scaffold app is named `auth`, which conflicts with `django.contrib.auth` if installed as `auth`. Use an app config `label` (e.g. `accounts`) or rename the app before adding to `INSTALLED_APPS`.
- **CSRF**: `CsrfViewMiddleware` is enabled; define how browser/SPA clients obtain and send CSRF tokens for `POST` auth endpoints, or use a documented exemption strategy for learning APIs only.
- **SQLite**: Default DB is fine for v1; session table uses `django_session`.

## Success metrics

- [ ] All v1 endpoints implemented and routed.
- [ ] Manual flow works: register → `GET /auth/me/` → logout → `GET /auth/me/` returns `401`.
- [ ] Session cookie set on login/register and cleared on logout.
- [ ] Test suite covers register, login, logout, me, and main validation/401 cases.
- [ ] CORS + credentials verified from `http://localhost:4000` (or configured origin).

## Future extensions (not v1)

- Enforce authentication on `POST/PUT/PATCH/DELETE` blog endpoints; set `author` from `request.user`.
- Role-based permissions (`is_staff`, custom groups).
- API keys aligned with OpenAPI `ApiKeyAuth`.
- Rate limiting on login/register.
- Switch to `django.contrib.auth.views` class-based templates only if a server-rendered UI is added.

## References

- Django auth: https://docs.djangoproject.com/en/stable/topics/auth/
- Project: `mysite/mysite/settings.py` (sessions, auth middleware, CORS)
- Project: `mysite/blog/models.py` (`Post.author`)
- OpenAPI (documentation today): `apis/openapi.yaml` — `ApiKeyAuth` / `X-API-Key`
