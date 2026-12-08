# College Management System — REST API Reference

## Overview

The College Management System provides a versioned REST API built using Flask and MySQL.

- API version: v1
- Base URL: `http://127.0.0.1:5000/api/v1`
- Request format: JSON
- Response format: JSON
- Authentication: Not yet implemented

## Health Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/health/database` | Database connectivity |

## Student Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/students` | Retrieve all students |
| GET | `/students/{id}` | Retrieve a student |
| POST | `/students` | Create a student |
| PUT | `/students/{id}` | Update a student |
| PATCH | `/students/{id}/verify` | Verify a student |
| DELETE | `/students/{id}` | Delete a student |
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
- Email must be valid and unique.
- Age must be an integer greater than or equal to 18.
- Department ID is optional but must reference an existing department when supplied.

## Department Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/departments` | Retrieve all departments |
| GET | `/departments/{id}` | Retrieve a department |
| POST | `/departments` | Create a department |
| PUT | `/departments/{id}` | Update a department |
| DELETE | `/departments/{id}` | Delete a department |

### Department Request Body

```json
{
    "name": "Computer Science",
    "code": "CSE"
}
```

### Validation Rules

- Department name and code are required.
- Department name and code must be unique.
- Department codes are normalized to uppercase.
- Codes may contain letters, numbers, underscores and hyphens.

### Department Deletion

Deleting a department sets the department ID of associated students to NULL.

Deletion is rejected when courses reference the department.

## Response Format

### Successful Response

```json
{
    "status": "success",
    "message": "Operation successful",
    "data": {}
}
```

The data field is included when the operation returns resource data. Health endpoints use their own lightweight response format.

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

Successful creation requests include a Location header identifying the newly created resource.

## Testing

Execute the complete automated test suite:

```cmd
python -m pytest -v
```

The Phase 3.10 baseline contains 65 passing tests covering database connectivity, CRUD operations, validation, API robustness, transaction rollback and foreign key integrity.

## Security Notice

Authentication and authorization are not yet implemented. The application is intended for local development and must not be exposed publicly in its current state.