# Employee Management System

A REST API for managing employee records. Built with Django and Django REST Framework.

## What This Does

This is a backend API that helps you manage employee information. Think of it as a digital employee database that other applications can connect to.

### Main Features

- Add, view, update, and delete employee records
- Full CRUD operations for departments
- Organize employees by department
- Search for employees by name or email
- Filter employees by department
- Export employee data to CSV or JSON files
- Automatic data validation (email format, age requirements, etc.)
- Transaction-based operations for data integrity
- UUID-based primary keys for security

## Project Structure

```
employee-management-system/
├── ems_project/          # Project settings
│   ├── settings.py       # Django configuration
│   ├── urls.py           # Main URL routing
│   └── wsgi.py           # WSGI application
├── employees/            # Employee app
│   ├── models.py         # Database models (Employee, Department)
│   ├── tests.py          # Test suite
│   ├── urls.py           # App URL routing
│   ├── admin.py          # Admin interface configuration
│   └── v1/               # API version 1
│       ├── serializers/  # Data validation and serialization
│       │   ├── employee.py
│       │   └── department.py
│       └── views/        # API endpoints
│           ├── employee.py
│           └── department.py
├── manage.py             # Django commands
├── requirements.txt      # Dependencies
├── .env                  # Configuration (not in git)
├── .env.example          # Configuration template
└── db.sqlite3            # SQLite database
```

## Installation

### Requirements
- Python 3.8 or higher
- pip (comes with Python)

### Setup Instructions

**1. Navigate to project folder**
```bash
cd employee-management-system
```

**2. Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Setup environment file**
```bash
cp .env.example .env
```
Edit `.env` if needed. Default settings work for development.

**5. Setup database**
```bash
python manage.py migrate
```

**6. Create admin user (optional)**
```bash
python manage.py createsuperuser
```

**7. Start server**
```bash
python manage.py runserver
```

The API is now running at: `http://localhost:8000/api/v1/`

**Test it:**
```bash
curl http://localhost:8000/api/v1/employees/
```

## API Endpoints

Base URL: `http://localhost:8000/api/v1/`

### Employee Endpoints

#### Create Employee
**POST** `/api/v1/employees/create/`

Request:
```json
{
    "name": "John Doe",
    "email": "john.doe@example.com",
    "age": 30,
    "department_name_input": "Engineering"
}
```

Response (201 Created):
```json
{
    "result": "success",
    "message": "Employee created successfully.",
    "records": {
        "id": "0ca2c2a2-f953-4fa6-810a-f5ae9207a788",
        "name": "John Doe",
        "email": "john.doe@example.com",
        "age": 30,
        "department": "uuid",
        "department_name": "Engineering",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-01T10:00:00Z"
    }
}
```

#### List Employees
**GET** `/api/v1/employees/`

Query parameters:
- `department` - Filter by department
- `search` - Search by name or email
- `page` - Page number
- `page_size` - Items per page

Response:
```json
{
    "result": "success",
    "response": [
        {
            "id": "uuid",
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30,
            "department_name": "Engineering",
            "created_at": "2025-10-01T10:00:00Z"
        }
    ],
    "count": 100,
    "has_next": true,
    "has_previous": false
}
```

#### Get Employee Details
**GET** `/api/v1/employees/{id}/`

Response:
```json
{
    "result": "success",
    "message": "Employee retrieved successfully.",
    "records": {
        "id": "uuid",
        "name": "John Doe",
        "email": "john.doe@example.com",
        "age": 30,
        "department": "uuid",
        "department_name": "Engineering",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-01T10:00:00Z"
    }
}
```

#### Update Employee
**PUT** `/api/v1/employees/{id}/update/`

Request:
```json
{
    "name": "John Updated",
    "email": "john.updated@example.com",
    "age": 31,
    "department": "uuid"
}
```

Response (200 OK):
```json
{
    "result": "success",
    "message": "Employee updated successfully.",
    "records": {
        "id": "uuid",
        "name": "John Updated",
        "email": "john.updated@example.com",
        "age": 31,
        "department": "uuid",
        "department_name": "Engineering",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-02T10:00:00Z"
    }
}
```

#### Partial Update
**PATCH** `/api/v1/employees/{id}/update/`

Request (only include fields you want to change):
```json
{
    "age": 32
}
```

#### Delete Employee
**DELETE** `/api/v1/employees/{id}/delete/`

Response (200 OK):
```json
{
    "result": "success",
    "message": "Employee \"John Doe\" deleted successfully."
}
```

#### Export Employees
**GET** `/api/v1/employees/export/?export_format=csv`
**GET** `/api/v1/employees/export/?export_format=json`

Downloads employee data as CSV or JSON file.

### Department Endpoints

#### List Departments
**GET** `/api/v1/departments/`

Query parameters:
- `search` - Search by department name
- `page` - Page number
- `page_size` - Items per page

Response:
```json
{
    "result": "success",
    "response": [
        {
            "id": "uuid",
            "name": "Engineering",
            "description": "Engineering Department",
            "employee_count": 15,
            "created_at": "2025-10-01T10:00:00Z"
        }
    ],
    "count": 5,
    "has_next": false,
    "has_previous": false
}
```

#### Get Department Details
**GET** `/api/v1/departments/{id}/`

Response:
```json
{
    "result": "success",
    "message": "Department retrieved successfully.",
    "records": {
        "id": "uuid",
        "name": "Engineering",
        "description": "Engineering Department",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-01T10:00:00Z"
    }
}
```

#### Create Department
**POST** `/api/v1/departments/create/`

Request:
```json
{
    "name": "Marketing",
    "description": "Marketing Department"
}
```

Response (201 Created):
```json
{
    "result": "success",
    "message": "Department created successfully.",
    "records": {
        "id": "uuid",
        "name": "Marketing",
        "description": "Marketing Department",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-01T10:00:00Z"
    }
}
```

#### Update Department
**PUT** `/api/v1/departments/{id}/update/`

Request:
```json
{
    "name": "Marketing Updated",
    "description": "Updated description"
}
```

#### Partial Update
**PATCH** `/api/v1/departments/{id}/update/`

Request:
```json
{
    "description": "New description"
}
```

#### Delete Department
**DELETE** `/api/v1/departments/{id}/delete/`

Response:
```json
{
    "result": "success",
    "message": "Department \"Marketing\" deleted successfully."
}
```

Note: Deleting a department will also delete all employees in that department (CASCADE).
Departments are also created automatically when adding employees with `department_name_input`.

## Testing

Run tests:
```bash
python manage.py test employees
```

Run specific test:
```bash
python manage.py test employees.tests.TestClassName
```

Test coverage:
- Employee and Department models
- CRUD operations for both employees and departments
- Data validation (email, age, uniqueness)
- Search and filtering
- Export functionality (CSV/JSON)
- Error handling and edge cases
- Transaction integrity

## Usage Examples

### Create Employee
```bash
curl -X POST http://localhost:8000/api/v1/employees/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Johnson",
    "email": "alice@example.com",
    "age": 28,
    "department_name_input": "HR"
  }'
```

### List Employees
```bash
curl http://localhost:8000/api/v1/employees/
```

### Search Employees
```bash
curl "http://localhost:8000/api/v1/employees/?search=Alice"
```

### Export to CSV
```bash
curl "http://localhost:8000/api/v1/employees/export/?export_format=csv" -o employees.csv
```

### Using Postman
1. Set base URL: `http://localhost:8000/api/v1/`
2. Add header: `Content-Type: application/json`
3. Use the endpoints listed above

## Admin Interface

Access at `http://localhost:8000/admin/` to manage data through a web interface.

You need to create a superuser first (see installation step 6).

## Technical Stack

- Python 3.8+
- Django 5.2.6
- Django REST Framework 3.16.1
- django-environ 0.12.0 (environment variable management)
- SQLite database (configurable via .env)

## Database Schema

**Department:**
- id (UUID)
- name (unique)
- description
- created_at, updated_at

**Employee:**
- id (UUID)
- name
- email (unique, validated)
- age (minimum 18)
- department_id (foreign key)
- created_at, updated_at

## Configuration

Configuration is managed through `.env` file. See `.env.example` for available options.

Key settings:
- `SECRET_KEY` - Django secret key (required)
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Comma-separated list of allowed domains
- `DATABASE_ENGINE` - Database engine (default: django.db.backends.sqlite3)
- `DATABASE_NAME` - Database name (default: db.sqlite3)
- `DEFAULT_PAGE_SIZE` - Default pagination size (default: 10)
- `MAX_PAGE_SIZE` - Maximum pagination size (default: 100)
- `TIME_ZONE` - Timezone (default: UTC)
- `LANGUAGE_CODE` - Language code (default: en-us)

## Security Notes

- Sensitive data stored in `.env` (not tracked in git)
- Email format validation
- Age validation (minimum 18 years)
- UUID primary keys for enhanced security
- Input validation via serializers
- Transaction-based operations for data integrity
- CSRF protection enabled
- SQL injection protection via Django ORM

## API Response Format

All API responses follow a consistent format:

**Success Response:**
```json
{
    "result": "success",
    "message": "Operation completed successfully.",
    "records": { /* data */ }
}
```

**Error Response:**
```json
{
    "result": "failure",
    "message": "Error description",
    "errors": {
        "field_name": "Error message"
    }
}
```

**List Response:**
```json
{
    "result": "success",
    "response": [ /* array of items */ ],
    "count": 100,
    "has_next": true,
    "has_previous": false
}
```

## Error Handling

The API returns appropriate HTTP status codes:
- `200 OK` - Successful GET, PUT, PATCH, DELETE
- `201 Created` - Successful POST
- `400 Bad Request` - Validation errors
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server errors

## License

Created for educational purposes.
