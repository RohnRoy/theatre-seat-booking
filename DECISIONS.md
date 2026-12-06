# Technical Decisions and Design Notes

## 1. Project Assumptions

The following assumptions were made while implementing the theatre seat booking system.

- Each theatre has one screen.
- Each theatre has a fixed seat layout.
- Different theatres can have different seat layouts.
- A show belongs to exactly one theatre.
- A show uses the seat layout configured for its theatre.
- Each show has an independent availability status for every seat.
- Customers can book multiple seats in one booking.
- Customers use their phone number to look up their bookings.
- A confirmed booking can be cancelled.
- Cancelled seats become available for other customers.
- Booking history should remain available after cancellation.

## 2. Technology Choices

### Backend: Django and Django REST Framework

Django provides the ORM, database transactions, migrations, authentication infrastructure, and administration interface.

Django REST Framework was selected to expose REST APIs for the frontend.

The backend is divided into three Django applications:

- `theatres`: Theatre and seat management.
- `shows`: Show management and show-specific seat availability.
- `bookings`: Booking creation, lookup, cancellation, and related business logic.

### Frontend: React and Vite

React was selected to build the interactive user interface.

Vite provides the development server and production build process.

React Router handles frontend navigation.

### Database: PostgreSQL

PostgreSQL was selected as the relational database because the application requires reliable transactions, relational constraints, and row-level locking for concurrent booking operations.

### Docker and Nginx

Docker Compose runs the database, backend, and frontend as separate services.

Nginx serves the optimized React production build and reverse-proxies API, admin, and static-file requests to the backend.

Nginx is used in the Docker deployment setup. It is not required for local development, where Vite and Django development servers can be used independently.

## 3. Database Design

The main database entities are:

### Theatre

Stores the theatre name and location.

### Seat

Stores the fixed seat layout of a theatre.

A seat belongs to one theatre and is identified by its row label and seat number.

A database uniqueness constraint prevents duplicate seat positions within the same theatre.

### Show

Represents a movie show at a theatre, including its movie title and start time.

### ShowSeat

Stores the availability of each theatre seat for a particular show.

A separate ShowSeat record is created for every seat when a show is created.

This provides an independent seat availability snapshot for each show.

Possible statuses:

- `AVAILABLE`
- `BOOKED`
- `HELD`

The `HELD` status exists in the data model, but the temporary seat-hold workflow is not implemented.

### Booking

Stores the customer name, phone number, booking code, show, booking status, and timestamps.

A UUID booking code is generated for each booking.

### BookingSeat

Connects a booking to the seats selected for that show.

The relationship is retained after cancellation so that booking history is not lost when seats are released.

## 4. Booking and Concurrency Handling

Preventing two customers from booking the same seat is one of the most important requirements.

The booking operation uses a database transaction and row-level locking.

The general flow is:

1. Validate the requested show and selected seats.
2. Start a database transaction.
3. Lock the relevant ShowSeat records.
4. Check that all requested seats belong to the selected show.
5. Verify that all requested seats are available.
6. Create the booking and its BookingSeat relationships.
7. Update the selected ShowSeat records to `BOOKED`.
8. Commit the transaction.

If a requested seat is already booked, the operation fails without partially creating a booking.

Seat records are locked in a consistent order to reduce the possibility of deadlocks when concurrent requests select overlapping seats.

Database uniqueness constraints provide additional protection against duplicate relationships.

## 5. Cancellation Behaviour

When a customer cancels a confirmed booking:

- The booking status changes to `CANCELLED`.
- The cancellation timestamp is recorded.
- The corresponding ShowSeat records are changed back to `AVAILABLE`.
- The original BookingSeat relationships are retained.

This preserves the booking history while allowing the seats to be booked again.

## 6. Edge Cases Considered

The implementation handles the following cases:

- Attempting to book an already booked seat.
- Selecting duplicate seat IDs in one request.
- Selecting seats that do not belong to the requested show.
- Attempting to book a show that has already started.
- Attempting to cancel an already cancelled booking.
- Looking up bookings with an invalid or missing phone number.
- Cancelling a booking using an invalid booking code.
- Creating duplicate seat positions within a theatre.
- Creating duplicate show-seat relationships.
- Running the demo data seed command more than once.
- Concurrent requests attempting to book overlapping seats.

## 7. Demo Data

The `seed_demo_data` management command creates two demo theatres:

- PVR Cinemas
- INOX

It also creates their seat layouts and upcoming demo shows.

The command is designed to be idempotent so it can run during container startup without repeatedly creating duplicate records.

## 8. Features Not Implemented

The following features were considered optional or outside the implemented scope:

### Temporary Seat Holds

The database supports a `HELD` seat status, but the five-minute temporary reservation workflow is not implemented.

There is no hold-expiry timestamp, automatic expiry process, or hold API.

### Payment Integration

The application does not integrate with a payment gateway. A booking is confirmed directly after successful seat allocation.

### Customer Identity Verification

Booking lookup and cancellation use a phone number and booking code, respectively. OTP verification and authenticated customer accounts are not implemented.

### Automatic Seat Release After Show Completion

Seats are not automatically released when a show ends. Booked seats remain associated with their bookings to preserve booking history. The application does not include a scheduled cleanup or background task for completed shows.

### Automated Show Management

Shows and theatre configurations can be managed through Django admin. A separate administrative frontend is not implemented.

## 9. Testing

The backend test suite covers:

- Theatre APIs.
- Show APIs.
- Booking creation.
- Booking validation.
- Booking cancellation.
- Seat availability updates.
- Demo data seeding and idempotency.
- Concurrent booking protection.

Tests can be executed with:

```bash
docker compose exec backend python manage.py test
```

## 10. AI Assistance Disclosure

AI assistance was used during development for implementation guidance, debugging, code review, and Docker configuration.
Never used any AI tools like,Codex,Cursor,Antigravity,Claude Code etc in IDE or CLI for this development. Used AI Assistance in browser and used ChatGPT only.No piad AI tools were used.

### External Project References

- Pretix: https://github.com/pretix/pretix
  - Reference for understanding event and ticket booking system concepts.
  - No Pretix source code was used.