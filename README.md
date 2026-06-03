# Events Platform Backend

This project is a Django REST API for an events platform with two user roles:
- `FACILITATOR` can create and manage events
- `SEEKER` can search and enroll in events

The implementation follows the backend assessment requirements closely and keeps the scope intentionally simple.

## Features

### Auth and users
- Signup with `email`, `password`, and `role`
- No username in the signup request
- Email OTP verification before login
- OTP is emailed to the user during signup
- JWT login with `email + password`
- Refresh token support with rotation enabled
- Role-based access control for seeker and facilitator actions

### Facilitator features
- Create, list, retrieve, update, and delete only their own events
- View `my-events` with:
  - total enrollments
  - available seats

### Seeker features
- Search upcoming events with filters:
  - `location`
  - `language`
  - `starts_after`
  - `starts_before`
  - `q`
- Enroll in an event
- Duplicate enrollment prevention
- Capacity checks
- Paginated upcoming and past enrollments

### General
- PostgreSQL-ready configuration
- UTC-based time handling
- Pagination on list APIs
- Useful DB indexes on `starts_at`, `language`, and `location`
- Postman collection included

## Project structure

```text
backend/
├── accounts/
├── events/
├── backend/
├── Ocean Across BE Dev Assessment.postman_collection.json
├── .env.example
├── manage.py
└── README.md
```

## Environment variables

Copy `.env.example` to `.env` and adjust values as needed.

```env
SECRET_KEY=change-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DATABASE_NAME=events_db
DATABASE_USER=postgres
DATABASE_PASSWORD=your_postgres_password
DATABASE_HOST=localhost
DATABASE_PORT=5432

OTP_TTL_MINUTES=5
OTP_MAX_ATTEMPTS=5

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
DEFAULT_FROM_EMAIL=your_email@gmail.com
EMAIL_TIMEOUT=20
```

## Local setup

### 1. Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the database

PostgreSQL is the primary database target for this assignment. Create the database and update `.env` if your credentials differ.

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Start the server

```bash
python manage.py runserver
```

Base URL:

```text
http://127.0.0.1:8000/
```

## Auth flow

1. Signup with email, password, and role
2. Read the OTP from the email inbox
3. Verify email using OTP
4. Login with email and password
5. Use the access token in the `Authorization` header

```text
Authorization: Bearer <ACCESS_TOKEN>
```

## API endpoints

### Auth

| Method | Endpoint              |
| ------ | --------------------- |
| POST   | `/auth/signup/`       |
| POST   | `/auth/verify-email/` |
| POST   | `/auth/login/`        |
| POST   | `/auth/refresh/`      |

### Facilitator

| Method | Endpoint                  | Description                     |
| ------ | ------------------------- | ------------------------------- |
| POST   | `/events/`                | Create event                    |
| GET    | `/events/`                | List own events                 |
| GET    | `/events/<id>/`           | Retrieve own event              |
| PUT    | `/events/<id>/`           | Update own event                |
| PATCH  | `/events/<id>/`           | Partially update own event      |
| DELETE | `/events/<id>/`           | Delete own event                |
| GET    | `/facilitator/my-events/` | Events with enrollment metadata |

### Seeker

| Method | Endpoint                     | Description            |
| ------ | ---------------------------- | ---------------------- |
| GET    | `/search/events/`            | Search upcoming events |
| POST   | `/events/<event_id>/enroll/` | Enroll in event        |
| GET    | `/enrollments/upcoming/`     | Upcoming enrollments   |
| GET    | `/enrollments/past/`         | Past enrollments       |

## Search examples

```text
/search/events/?location=Online
/search/events/?language=English
/search/events/?q=django
/search/events/?starts_after=2026-01-01
/search/events/?starts_before=2026-12-31
```

Filters can be combined. Results are ordered by nearest upcoming events first.

## Email setup

For real OTP delivery, configure SMTP values in `.env`.

For Gmail:

1. Turn on 2-factor authentication for the Gmail account.
2. Generate a Google App Password.
3. Set these env vars in `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
DEFAULT_FROM_EMAIL=your_email@gmail.com
```

## Postman collection

The repository includes:

```text
Ocean Across BE Dev Assessment.postman_collection.json
```

Import it into Postman and update the collection variables for tokens and event IDs.

## Design decisions

- Used Django’s default `User` model, as required
- Stored roles in a separate `UserProfile`
- Used OTP verification before login
- Kept JWT auth simple with a custom email-based login endpoint
- Used DRF permissions and queryset scoping for RBAC and ownership
- Added DB indexes only where the assignment explicitly suggested them

## Trade-offs

- SMTP credentials are required to send real OTP emails in development or production
- No background jobs or scheduled emails were added because they are bonus scope
- Refresh token rotation is enabled, but blacklist handling was intentionally not added to keep the project simple
