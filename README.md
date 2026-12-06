# Theatre Seat Booking System

A full-stack theatre seat booking application built with Django REST Framework, React, and PostgreSQL.

Users can browse theatres and upcoming shows, view seat availability, book multiple seats, look up bookings using their phone number, and cancel confirmed bookings.

## Features

- Browse multiple theatres and their locations.
- View upcoming shows for each theatre.
- View seat layouts and availability for individual shows.
- Book multiple available seats in a single booking.
- Prevent double booking through database transactions and row-level locking.
- Look up bookings using a phone number.
- Cancel confirmed bookings and release their seats.
- Maintain booking history after cancellation.
- Django admin interface for managing theatres, seats, and shows.
- Demo data seeding through a Django management command.
- Docker-based setup with PostgreSQL, Django, and Nginx.
- Automated backend tests.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 |
| Build tool | Vite |
| Routing | React Router |
| Backend | Python, Django 5.2 |
| API | Django REST Framework |
| Database | PostgreSQL 16 |
| Application server | Gunicorn |
| Web server / reverse proxy | Nginx |
| Containerization | Docker and Docker Compose |

## Project Structure

```text
theatre-seat-booking/
├── backend/
│   ├── apps/
│   │   ├── theatres/
│   │   ├── shows/
│   │   └── bookings/
│   ├── config/
│   ├── scripts/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   └── nginx.conf
├── .env.example
├── docker-compose.yml
└── README.md
```

## Getting Started with Docker

### Prerequisites

- Docker Engine
- Docker Compose v2

### 1. Clone the repository

```bash
git clone https://github.com/RohnRoy/theatre-seat-booking.git
cd theatre-seat-booking
```

### 2. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Generate a Django secret key:

```bash
openssl rand -hex 32
```

Update `.env` with your own database password and generated secret key.

Example:

```env
DB_NAME=theatre_booking
DB_USER=theatre_user
DB_PASSWORD=your_secure_database_password
SECRET_KEY=your_generated_django_secret_key
DEBUG=0
ALLOWED_HOSTS=localhost,127.0.0.1
```

Do not commit `.env` or expose its values publicly.

### 3. Build and start the application

```bash
docker compose up --build -d
```

Docker Compose starts:

- PostgreSQL database
- Django backend
- React frontend served by Nginx

The backend waits for PostgreSQL to become healthy before starting.

On startup, the backend automatically:

1. Applies database migrations.
2. Collects static files.
3. Runs the demo data seeding command.
4. Starts Gunicorn.

### 4. Open the application

Frontend:

http://localhost:5173

Backend API:

http://localhost:5173/api/

Django admin:

http://localhost:5173/admin/

To create an administrator account:

```bash
docker compose exec backend python manage.py createsuperuser
```

### 5. Check container status

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f
```

Stop the application:

```bash
docker compose down
```

To remove the database volume and all persisted database data as well:

```bash
docker compose down -v
```

**Warning:** The `-v` option permanently deletes the PostgreSQL data volume.

## Local Development (Without Docker)

For frontend and backend development, Nginx is not required.

- Frontend: Vite development server.
- Backend: Django development server.
- API requests can be proxied through Vite.
- Docker uses Nginx to serve the production frontend build and reverse-proxy backend requests.

## Demo Data

The application automatically seeds demo data when the backend container starts.

The seed command creates:

- PVR Cinemas — Lulu Mall, Kochi, Kerala
- INOX — Centre Square Mall, Ernakulam, Kerala

It also creates seat layouts and upcoming demo shows.

The seed command is designed to be idempotent, so restarting the application does not repeatedly create duplicate demo data.

## API Endpoints

All API endpoints are prefixed with `/api/`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/theatres/` | List theatres |
| GET | `/api/theatres/{id}/` | Get theatre details |
| GET | `/api/shows/` | List upcoming shows |
| GET | `/api/shows/?theatre_id={id}` | Filter shows by theatre |
| GET | `/api/shows/{id}/` | Get show details and seat availability |
| POST | `/api/bookings/` | Create a booking |
| GET | `/api/bookings/lookup/?phone_number={number}` | Look up bookings by phone number |
| POST | `/api/bookings/{booking_code}/cancel/` | Cancel a booking |

### Create a booking

Request:

```http
POST /api/bookings/
Content-Type: application/json
```

Example body:

```json
{
  "show_id": 1,
  "seat_ids": [1, 2],
  "customer_name": "Test Customer",
  "phone_number": "9876543210"
}
```

A successful response includes a unique booking code.

### Look up bookings

```http
GET /api/bookings/lookup/?phone_number=9876543210
```

### Cancel a booking

```http
POST /api/bookings/{booking_code}/cancel/
```

Replace `{booking_code}` with the UUID returned when the booking was created.

## Database Design

The application uses the following main entities:

- **Theatre:** Stores theatre name and location.
- **Seat:** Stores the fixed seat layout belonging to a theatre.
- **Show:** Represents a movie show at a theatre.
- **ShowSeat:** Stores the availability status of each seat for a particular show.
- **Booking:** Stores customer and booking information.
- **BookingSeat:** Connects a booking to its selected show seats and preserves booking history.

Each show receives its own snapshot of the theatre's seats through `ShowSeat` records.

Seat statuses:

- `AVAILABLE`
- `BOOKED`
- `HELD`

The `HELD` status is reserved in the data model for potential temporary seat reservations. The five-minute seat-hold workflow is not implemented.

## Concurrency and Booking Safety

Booking operations use database transactions and row-level locking to protect against concurrent booking attempts.

The booking service locks the relevant show-seat records before validating and updating their statuses.

This helps ensure that two customers cannot successfully book the same seat for the same show at the same time.

Database constraints also enforce seat uniqueness per theatre, show, and booking.

When a booking is cancelled:

- Its status changes to `CANCELLED`.
- Its cancellation timestamp is recorded.
- Its booked seats become available again.
- The original booking-seat relationships are retained as history.

## Running Backend Tests

The backend test suite can be executed inside the running Docker container:

```bash
docker compose exec backend python manage.py test
```

The tests cover theatre, show, and booking APIs, booking validation, cancellation, demo data seeding, and concurrent booking scenarios.

## Limitations and Future Improvements

The following features are not implemented:

- Five-minute temporary seat holds and automatic hold expiration.
- Payment gateway integration.
- OTP or other customer identity verification for booking lookup and cancellation.
- Automated show administration workflows outside the Django admin interface.

The current application focuses on theatre discovery, seat selection, booking, cancellation, and concurrent booking protection.

## License

This repository was created as a software development assignment.
