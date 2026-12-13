# Final Project – Advanced Feature

## Project Overview

This final project extends a FastAPI and PostgreSQL calculator application by introducing an advanced **Calculation History Dashboard**.

The dashboard allows authenticated users to view their previous calculations in one place. Calculation history is associated with individual user accounts to ensure users can only access their own records.

The application uses Python, FastAPI, SQLAlchemy, PostgreSQL, and JWT authentication. Users can register, log in, perform calculations, manage calculation records, and review their calculation history through a frontend interface and REST API.

The project also includes automated testing, Docker containerization, and a GitHub Actions CI/CD pipeline.

## Technologies Used

- Python 3.14
- FastAPI
- SQLAlchemy
- PostgreSQL 16
- Pydantic
- Argon2
- PyJWT
- HTML, CSS, and JavaScript
- Docker and Docker Compose
- Pytest
- Playwright
- GitHub Actions
- Trivy

## Application Features

### 1. JWT Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Authenticate a user and generate a JWT |
| GET | `/me` | Retrieve the authenticated user's profile |

- Passwords are hashed using Argon2.
- JWT access tokens expire after 30 minutes.
- Tokens are stored in browser localStorage.
- Protected endpoints require a valid Bearer token.

### 2. BREAD Calculation Operations

The application implements Browse, Read, Edit, Add, and Delete operations for calculations.

| Operation | Method | Endpoint | Description |
|---|---|---|---|
| Browse | GET | `/calculations/` | View calculations |
| Read | GET | `/calculations/{calculation_id}` | Retrieve an individual calculation |
| Edit | PUT | `/calculations/{calculation_id}` | Update a calculation |
| Add | POST | `/calculations/` | Create a calculation |
| Delete | DELETE | `/calculations/{calculation_id}` | Delete a calculation |

Supported arithmetic operations include addition, subtraction, multiplication, and division.

### 3. Calculation History Dashboard

The advanced feature introduces a dashboard for reviewing previous calculations.

- Displays calculation history for the authenticated user.
- Retrieves saved calculation records from the application.
- Keeps calculation records associated with individual user accounts.
- Restricts access to each user's own calculation data.

### 4. User-Specific Data Access

- Each calculation is associated with a user through a foreign key.
- Users must authenticate before accessing protected calculation endpoints.
- Users can only access calculations they own.
- Calculation records are filtered by the authenticated user's ID.

### 5. Frontend

The application includes the following frontend pages:

- `register.html` – User registration.
- `login.html` – User login and JWT authentication.
- `index.html` – Calculator interface, BREAD operations, and calculation history dashboard.

The frontend supports calculation management and input validation.

### 6. User API

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users/register` | Register a user |
| POST | `/users/login` | Log in |
| GET | `/users/` | View users |
| GET | `/users/{user_id}` | Retrieve an individual user |

## Running the Application

### Prerequisites

- Python 3.14
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/zca3-ui/Final-Project-Advanced-Feature.git
cd Final-Project-Advanced-Feature
```

### 2. Start the application

```bash
docker compose up --build -d
```

### 3. Access the application

- Homepage: http://localhost:8000
- Registration: http://localhost:8000/register
- Login: http://localhost:8000/login
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- pgAdmin: http://localhost:5050

## Running Automated Tests

The project includes unit, integration, and Playwright end-to-end tests.

### 1. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start PostgreSQL

```bash
docker compose up -d db
```

### 4. Initialize the development database

```bash
docker exec -i postgres_db psql -U postgres -d fastapi_db < sql/01_schema.sql
docker exec -i postgres_db psql -U postgres -d fastapi_db < sql/04_add_password_hash.sql
```

Create the SQLAlchemy tables:

```bash
python -c "from app.database.connection import Base, engine; from app.database.models import User, Calculation; Base.metadata.create_all(bind=engine)"
```

### 5. Create the API test database

If the test database does not already exist:

```bash
docker exec postgres_db createdb -U postgres fastapi_test_db
```

### 6. Install Playwright

```bash
playwright install chromium
```

### 7. Run all tests

```bash
pytest -v
```

To run individual test groups:

```bash
pytest tests/unit/ -v
pytest tests/integration/ -v
pytest tests/e2e/ -v
```

## CI/CD

GitHub Actions automates the project's testing and Docker image workflow.

The pipeline:

1. Sets up PostgreSQL for automated testing.
2. Runs unit, integration, and end-to-end tests.
3. Builds the Docker image.
4. Scans the image for vulnerabilities using Trivy.
5. Pushes the Docker image to Docker Hub after a successful push to the `main` branch, provided the required Docker Hub secrets are configured.

## Docker Hub

[FastAPI Calculation API – Docker Hub](https://hub.docker.com/repository/docker/zca3/fastapi-calculation-api/general)

## GitHub Repository

[Final Project – Advanced Feature](https://github.com/zca3-ui/Final-Project-Advanced-Feature)