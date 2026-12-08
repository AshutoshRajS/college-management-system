# College Management System — REST API Reference

## Overview

The College Management System provides a versioned REST API built using Flask and MySQL.

- API version: v1
- Base URL: `http://127.0.0.1:5000/api/v1`
- Request format: JSON
- Response format: JSON
- Authentication: Not yet implemented
- Swagger UI: `http://127.0.0.1:5000/docs`
- OpenAPI specification: `http://127.0.0.1:5000/openapi.yaml`

All endpoints listed below are relative to the API base URL.

## Health Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/health/database` | Database connectivity |

## Student Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/students` | Retrieve all students |
| GET | `/students/{student_id}` | Retrieve a student |
| POST | `/students` | Create a student |
| PUT | `/students/{student_id}` | Update a student |
| PATCH | `/students/{student_id}/verify` | Verify a student |
| DELETE | `/students/{student_id}` | Delete a student |
| GET | `/students/search?q=keyword` | Search students |

### Student Request Body

```json
{
    "name": "Aman Kumar",
    "city": "Patna",
    "email": "aman@example.com",
    "age": 22,
    "department_id": null
}
```

### Validation Rules

- Name and city are required and must not exceed 50 characters.
- Email must be valid, unique and must not exceed 100 characters.
- Email addresses are normalized to lowercase.
- Age must be an integer greater than or equal to 18.
- Department ID is optional but must reference an existing department when supplied.
- The search keyword must not be empty.

### Student Verification

The verification endpoint updates the student's verification status to true.

## Department Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/departments` | Retrieve all departments |
| GET | `/departments/{department_id}` | Retrieve a department |
| POST | `/departments` | Create a department |
| PUT | `/departments/{department_id}` | Update a department |
| DELETE | `/departments/{department_id}` | Delete a department |

### Department Request Body

```json
{
    "name": "Computer Science",
    "code": "CSE"
}
```

### Validation Rules

- Department name and code are required.
- Department names must not exceed 50 characters.
- Department codes must not exceed 10 characters.
- Department name and code must be unique.
- Department codes are normalized to uppercase.
- Codes may contain letters, numbers, underscores and hyphens.

### Department Deletion

Deleting a department sets the department ID of associated students to NULL.

Deletion is rejected when courses reference the department. Such requests return HTTP 409 Conflict.

## Course Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/courses` | Retrieve all courses |
| GET | `/courses/{course_id}` | Retrieve a course |
| POST | `/courses` | Create a course |
| PUT | `/courses/{course_id}` | Update a course |
| DELETE | `/courses/{course_id}` | Delete a course |

### Course Request Body

```json
{
    "code": "CS201",
    "name": "Software Engineering",
    "credits": 3,
    "department_id": 1
}
```

### Validation Rules

- Course code, name, credits and department ID are required.
- Course codes must be unique and must not exceed 15 characters.
- Course codes may contain letters, numbers, underscores and hyphens.
- Course codes are normalized to uppercase.
- Course names must not exceed 100 characters.
- Leading and trailing whitespace is removed from course names and codes.
- Credits must be integers between 1 and 6, inclusive.
- Department ID must be a positive integer.
- Every course must belong to an existing department.
- Boolean values are not accepted as credits or department IDs.

### Department-Based Course Filtering

Courses can be filtered using the optional `department_id` query parameter.

Example:

```http
GET /api/v1/courses?department_id=2
```

Filtering behavior:

| Condition | Response |
|---|---|
| No department filter | All courses |
| Existing department with courses | Matching courses |
| Existing department without courses | Empty list |
| Invalid department ID | HTTP 400 |
| Nonexistent department | HTTP 400 |

### Course Response Example

```json
{
    "status": "success",
    "message": "Course retrieved successfully",
    "data": {
        "id": 9,
        "code": "CS201",
        "name": "Software Engineering",
        "credits": 3,
        "department_id": 1,
        "department_name": "Computer Science",
        "department_code": "CSE",
        "created_at": "Tue, 08 Dec 2026 18:00:00 GMT"
    }
}
```

Course responses include department information obtained through SQL joins. The ID and timestamp above are illustrative.

### Course Deletion

Courses referenced by existing student enrollments cannot be deleted.

The database enforces this restriction through foreign key constraints using `ON DELETE RESTRICT`.

An attempted deletion that violates this constraint returns HTTP 409 Conflict.

## Response Format

### Successful Response

```json
{
    "status": "success",
    "message": "Operation successful",
    "data": {}
}
```

The `data` field is included when the operation returns resource data. It may contain an object or an array depending on the endpoint.

Health endpoints use their own lightweight response format.

### Error Response

```json
{
    "status": "error",
    "message": "Student not found.",
    "error": {
        "code": "NOT_FOUND"
    }
}
```

### Application Error Codes

| Error Code | HTTP Status | Description |
|---|---|---|
| VALIDATION_ERROR | 400 | Business validation failed |
| BAD_REQUEST | 400 | Malformed request |
| NOT_FOUND | 404 | Requested resource does not exist |
| METHOD_NOT_ALLOWED | 405 | Unsupported HTTP method |
| CONFLICT | 409 | Database constraint violation |
| UNSUPPORTED_MEDIA_TYPE | 415 | Unsupported request content type |
| DATABASE_ERROR | 500 | Database operation failed |
| INTERNAL_SERVER_ERROR | 500 | Unexpected application error |

## HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful operation |
| 201 | Resource created |
| 400 | Invalid request |
| 404 | Resource not found |
| 405 | Method not allowed |
| 409 | Database constraint conflict |
| 415 | Unsupported media type |
| 500 | Internal server or database error |
| 503 | Database unavailable |

Successful resource creation requests include a `Location` header identifying the newly created resource.

Example:

```http
HTTP/1.1 201 Created
Location: /api/v1/courses/9
Content-Type: application/json
```

## Interactive API Documentation

Start the Flask development server:

```cmd
python run.py
```

Open Swagger UI in a browser:

```text
http://127.0.0.1:5000/docs
```

The OpenAPI specification is available at:

```text
http://127.0.0.1:5000/openapi.yaml
```

Swagger UI provides interactive API documentation and allows developers to execute documented API requests directly from the browser.

The OpenAPI specification is maintained in `docs/openapi.yaml`.

## Testing

Execute the complete automated test suite:

```cmd
python -m pytest -v
```

### Course Management Tests

Execute repository integration tests:

```cmd
python -m pytest tests/test_course_repository.py -v
```

Execute service unit tests:

```cmd
python -m pytest tests/test_course_service.py -v
```

Execute REST API integration tests:

```cmd
python -m pytest tests/test_course_api.py -v
```

### Verified Testing Baseline

| Test Category | Passing Tests |
|---|---:|
| Phase 3 baseline | 65 |
| Course repository integration tests | 13 |
| Course service unit tests | 41 |
| Course REST API integration tests | 35 |
| **Total** | **154** |

The automated test suite covers:

- Database connectivity and schema verification.
- Repository CRUD operations.
- Business logic and input validation.
- REST API integration.
- Department-based course filtering.
- Course-code normalization.
- Duplicate record handling.
- HTTP status codes and response formats.
- Resource creation Location headers.
- Malformed requests and unsupported content types.
- Transaction commit and rollback.
- Foreign key integrity.
- Database dependency failures.

Repository and API integration tests use the configured development database and create temporary records for testing. Service unit tests use mocked dependencies.

### Pending Test Coverage

- Enrolled course deletion restriction through the REST API.
- Swagger UI endpoint availability.
- OpenAPI specification availability.
- OpenAPI specification validation.
- Consistency between documented and registered API routes.

## Security Notice

Authentication and authorization are not yet implemented.

The application is intended for local development and must not be exposed publicly in its current state.

Database credentials must be configured through environment variables and must not be committed to version control.