# College Management System — Backend Architecture

## Overview

The application follows a layered architecture to separate HTTP request handling, business logic, database operations and infrastructure concerns.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Backend framework | Flask |
| Database | MySQL |
| Database driver | PyMySQL |
| Configuration | python-dotenv |
| Testing | pytest |
| Version control | Git and GitHub |
| API documentation | OpenAPI and Swagger UI |

## Architecture

```mermaid
flowchart TD
    A[Client] --> B[Flask Application]
    B --> C[Route Layer]
    C --> D[Service Layer]
    D --> E[Repository Layer]
    E --> F[Database Connection Layer]
    F --> G[(MySQL Database)]
    C --> H[Response Utilities]
    D -. Exceptions .-> I[Global Error Handlers]
    E -. Exceptions .-> I
    I --> H
    H --> A
```

## Application Layers

### Application Factory

File: `app/__init__.py`

Creates and configures the Flask application, registers Blueprints and initializes centralized error handlers.

### Route Layer

Directory: `app/routes/`

Responsible for HTTP request handling, JSON parsing, URL parameters, query parameters and HTTP responses.

### Service Layer

Directory: `app/services/`

Responsible for business logic, input validation, normalization and resource existence checks.

### Repository Layer

Directory: `app/repositories/`

Responsible for executing parameterized SQL queries and performing database CRUD operations.

### Database Layer

File: `app/database.py`

Manages MySQL connections, cursors, transaction commits, rollbacks and connection cleanup.

### Exception Handling

Files: `app/exceptions.py` and `app/error_handlers.py`

Converts application and database exceptions into standardized HTTP responses without exposing unexpected internal exception details.

### Response Utilities

File: `app/utils/responses.py`

Provides reusable JSON response functions for successful and unsuccessful operations.

## Request Lifecycle

1. A client sends an HTTP request.
2. Flask matches the request to a registered route.
3. The route extracts the request data.
4. The service validates the input.
5. The repository executes a parameterized SQL query.
6. The database layer commits or rolls back the transaction.
7. The route generates a JSON response.
8. Flask returns the HTTP response to the client.

## Database Design

The database contains seven academic entities:

- Departments
- Students
- Courses
- Semesters
- Enrollments
- Attendance
- Results

The current REST API exposes student and department management. The remaining academic entities will be exposed in Phase 4.

## Testing Strategy

The backend uses pytest for unit tests, integration tests, regression tests and dependency failure simulation.

Tests verify input validation, database connectivity, CRUD operations, exception handling, transaction rollback and foreign key constraints.

## Architectural Benefits

- Separation of concerns
- Maintainability
- Reusable business logic
- Independent testing of components
- Consistent API responses
- Extensibility for future modules

## Current Limitations

Authentication, authorization, production deployment, connection pooling, pagination and rate limiting are not yet implemented.

Integration tests currently use the configured development database. A dedicated test database should be introduced before production deployment.