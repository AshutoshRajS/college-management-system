# Python Database Connectivity

## Overview

Phase 2 implements the database access and business logic layers of the College Management System using Python and PyMySQL.

## Architecture

The application follows a layered architecture:

- Configuration layer
- Database access layer
- Repository layer
- Service layer

## Configuration

Database credentials are loaded from environment variables using python-dotenv.

The application uses a dedicated MySQL user with restricted permissions.

## Database Operations

The StudentRepository supports:

- Creating students
- Retrieving student records
- Updating student information
- Deleting students
- Verifying students
- Searching students
- Counting student records

The DepartmentRepository provides department retrieval and lookup operations.

## Transaction Management

Database connections are managed using Python context managers.

Successful operations are committed, while failed operations are rolled back. Connections are closed after execution.

## Security

- Environment-based credentials
- Parameterized SQL queries
- Restricted database permissions
- Input validation
- Database constraint enforcement

## Testing

The project includes database connectivity tests, repository integration tests and service validation tests.

Run the tests using:

`python -m pytest -v`

Verify database connectivity using:

`python -m scripts.check_connection`

## Future Improvements

- Flask REST API integration
- Pagination
- SQLAlchemy ORM migration
- Connection pooling
- Multi-operation transaction support
- Authentication and authorization