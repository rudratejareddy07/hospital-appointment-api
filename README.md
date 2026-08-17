# Hospital Appointment Management API

A comprehensive FastAPI-based RESTful API for managing hospital appointments, patients, and doctors with database-backed persistence, automated migrations, and containerized deployment.

## Features

- **Patient Management**: Create and manage patient records with unique email validation
- **Doctor Management**: Manage doctor profiles with specialization information
- **Appointment Management**: Schedule appointments with automatic overlap detection
- **Overlap Prevention**: Prevents overlapping appointments for the same doctor
- **Database Migrations**: Alembic-based schema management for reproducible deployments
- **Comprehensive Testing**: 97% test coverage with 24 test cases covering all scenarios
- **Containerization**: Docker support for easy deployment
- **CI/CD Pipeline**: Automated testing, linting, security scanning, and Docker Hub publishing via GitHub Actions

## Technology Stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy with SQLAlchemy ORM
- **Database**: SQLite (default, easily configurable to PostgreSQL, MySQL, etc.)
- **Validation**: Pydantic v2
- **Testing**: Pytest with pytest-cov
- **Linting**: Ruff
- **Security**: Bandit
- **Database Migrations**: Alembic
- **Containerization**: Docker
- **CI/CD**: GitHub Actions

## Project Structure

```
hospital-appointement-api/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── database.py                # Database configuration and session management
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── patient.py
│   │   ├── doctor.py
│   │   └── appointment.py
│   ├── schemas/                   # Pydantic schemas for request/response validation
│   │   ├── __init__.py
│   │   ├── patient.py
│   │   ├── doctor.py
│   │   └── appointment.py
│   ├── routers/                   # FastAPI route handlers
│   │   ├── __init__.py
│   │   ├── patients.py
│   │   ├── doctors.py
│   │   └── appointments.py
│   └── services/                  # Business logic layer (optional)
├── tests/
│   └── test_api_endpoints.py      # Comprehensive test suite
├── alembic/                       # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── [migration files].py
├── .github/
│   └── workflows/
│       └── ci-cd.yml              # GitHub Actions CI/CD pipeline
├── Dockerfile                     # Docker container configuration
├── alembic.ini                    # Alembic configuration
├── requirements.txt               # Python dependencies
├── hospital.db                    # SQLite database (generated at runtime)
└── README.md                      # This file
```

## Installation

### Prerequisites

- Python 3.12 or higher
- pip or poetry for package management
- Git for version control

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd hospital-appointement-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start the development server**
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`

6. **Access API documentation**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## Docker Setup

### Build and Run Locally

```bash
# Build the Docker image
docker build -t hospital-appointment-api .

# Run the container
docker run -p 8000:8000 hospital-appointment-api
```

The API will be available at `http://localhost:8000`

### Pull from Docker Hub

```bash
# Pull the latest image
docker pull <dockerhub-username>/hospital-appointment-api:latest

# Run the container
docker run -p 8000:8000 <dockerhub-username>/hospital-appointment-api:latest
```

## API Endpoints

### Patients

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/patients` | Retrieve all patients |
| POST | `/patients` | Create a new patient |
| GET | `/patients/{id}` | Retrieve a patient by ID |

**Example Request (Create Patient)**:
```bash
curl -X POST "http://localhost:8000/patients" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "5551234567"
  }'
```

### Doctors

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/doctors` | Retrieve all doctors |
| POST | `/doctors` | Create a new doctor |
| GET | `/doctors/{id}` | Retrieve a doctor by ID |

**Example Request (Create Doctor)**:
```bash
curl -X POST "http://localhost:8000/doctors" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Dr. Smith",
    "specialization": "Cardiology"
  }'
```

### Appointments

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/appointments` | Retrieve all appointments |
| POST | `/appointments` | Create a new appointment |
| GET | `/appointments/{id}` | Retrieve an appointment by ID |

**Example Request (Create Appointment)**:
```bash
curl -X POST "http://localhost:8000/appointments" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "doctor_id": 1,
    "appointment_start": "2026-08-15T10:00:00",
    "appointment_end": "2026-08-15T11:00:00"
  }'
```

### Health Checks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check status |

## Business Rules

### Overlapping Appointments Prevention

The system prevents overlapping appointments for the same doctor. An appointment cannot be created if its time range overlaps with an existing appointment for that doctor.

**Overlap Detection Logic**:
```
If: existing_start < new_end AND existing_end > new_start
Then: Reject new appointment with HTTP 409 Conflict
```

**Examples**:
- **Existing appointment**: 10:00 - 11:00
- **Rejected**: 10:30 - 11:30 (overlaps)
- **Allowed**: 11:00 - 12:00 (adjacent, no overlap)
- **Allowed**: Same time slot for different doctor

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run with Coverage

```bash
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

Current coverage: **97%** (exceeds 85% requirement)

### Run Specific Test Class

```bash
pytest tests/test_api_endpoints.py::TestAppointmentAPI -v
```

### Run Linting

```bash
ruff check app/ tests/
```

### Run Security Scan

```bash
bandit -r app/ -ll
```

## Database Migrations

### Create New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migrations

```bash
alembic downgrade -1
```

### View Migration History

```bash
alembic current
alembic history
```

## CI/CD Pipeline

The project includes a comprehensive GitHub Actions workflow that:

1. **Linting Gate**: Validates code quality with Ruff
2. **Test Coverage Gate**: Runs pytest with minimum 85% coverage requirement
3. **Security Gate**: Performs security scanning with Bandit
4. **Build & Push**: Builds Docker image and pushes to Docker Hub (main branch only)

### Environment Variables Required

For Docker Hub publishing, set these secrets in GitHub repository settings:
- `DOCKERHUB_USERNAME`: Your Docker Hub username
- `DOCKERHUB_TOKEN`: Your Docker Hub personal access token

## Data Models

### Patient
```python
{
  "id": int,
  "name": str,
  "email": str (unique),
  "phone": str
}
```

### Doctor
```python
{
  "id": int,
  "name": str,
  "specialization": str
}
```

### Appointment
```python
{
  "id": int,
  "patient_id": int (foreign key),
  "doctor_id": int (foreign key),
  "appointment_start": datetime,
  "appointment_end": datetime
}
```

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- **200 OK**: Successful GET request
- **201 Created**: Successful POST request
- **400 Bad Request**: Invalid input (e.g., appointment_start >= appointment_end)
- **404 Not Found**: Resource not found
- **409 Conflict**: Business rule violation (e.g., duplicate email, overlapping appointment)
- **500 Internal Server Error**: Server-side error

## Development

### Code Structure

- **Models** (`app/models/`): SQLAlchemy ORM definitions for database tables
- **Schemas** (`app/schemas/`): Pydantic models for request/response validation
- **Routers** (`app/routers/`): FastAPI route handlers for each resource
- **Database** (`app/database.py`): SQLAlchemy engine and session configuration
- **Main** (`app/main.py`): FastAPI application factory and configuration

### Adding New Features

1. Create model in `app/models/`
2. Create schema in `app/schemas/`
3. Create router in `app/routers/`
4. Create migration: `alembic revision --autogenerate -m "..."`
5. Add tests in `tests/`
6. Update this README

## Performance Considerations

- Database queries are optimized with indexes on foreign keys and email fields
- Test fixtures use fresh database instances per test function
- Connection pooling via SQLAlchemy SessionLocal
- Uvicorn configured for production-ready deployment

## Security

- Email validation using Pydantic-email-validator
- Unique constraints on patient emails
- Foreign key relationships enforced at database level
- Input validation on all API endpoints
- CORS can be configured as needed
- Bandit security scanning in CI/CD pipeline

## Troubleshooting

### Database Lock Issues

If you encounter SQLite database lock errors:
```bash
rm hospital.db
alembic upgrade head
```

### Import Errors

Ensure the virtual environment is activated:
```bash
source venv/bin/activate  # or: venv\Scripts\activate on Windows
```

### Port Already in Use

Change the port when running the server:
```bash
uvicorn app.main:app --port 8001
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Ensure tests pass: `pytest tests/`
4. Ensure linting passes: `ruff check app/`
5. Ensure security scan passes: `bandit -r app/ -ll`
6. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please create an issue in the repository.

---

**Version**: 1.0.0  
**Last Updated**: 2026-08-13  
**Status**: Production Ready
