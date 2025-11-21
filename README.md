# Movie Ticket Booking System

A Django-based backend for a movie ticket booking system.

## Features
- **Authentication**: Signup and Login with JWT.
- **Movies & Shows**: Browse movies and available shows.
- **Booking**: Book seats and cancel bookings.
- **Concurrency Handling**: Prevents double booking of the same seat.
- **Documentation**: Swagger UI for API exploration.

## Tech Stack
- Python 3.12+
- Django 5.0+
- Django REST Framework
- SimpleJWT
- drf-yasg (Swagger)

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd moviebooking
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Seed the database (Optional):**
    ```bash
    python seed_script.py
    ```

6.  **Run the server:**
    ```bash
    python manage.py runserver
    ```

## API Documentation
Once the server is running, visit:
- **Swagger UI:** [http://127.0.0.1:8000/swagger/](http://127.0.0.1:8000/swagger/)
- **Redoc:** [http://127.0.0.1:8000/redoc/](http://127.0.0.1:8000/redoc/)

## API Endpoints

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| POST | `/api/signup/` | Register a new user | No |
| POST | `/api/login/` | Login and get JWT tokens | No |
| GET | `/api/movies/` | List all movies | No |
| GET | `/api/movies/<id>/shows/` | List shows for a movie | No |
| POST | `/api/shows/<id>/book/` | Book a seat | Yes |
| GET | `/api/my-bookings/` | List user's bookings | Yes |
| POST | `/api/bookings/<id>/cancel/` | Cancel a booking | Yes |

## Testing
Run the unit tests:
```bash
python manage.py test api
```
