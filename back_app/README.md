# TrueMed Backend Interview Coding Exam

Welcome to the TrueMed backend coding exam! This project is a simplified version of our production API, using the same architectural patterns and conventions. Your task is to demonstrate your ability to understand our codebase patterns and extend the application.

## Setup

```bash
# 1. Create a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set the environment to test mode
set FLASK_SERVER_ENV=test       # Windows
# export FLASK_SERVER_ENV=test  # macOS/Linux

# 4. Initialize the database (optional — for interactive development)
python manage.py init-db

# 5. Run the development server (optional — for manual testing)
python manage.py

# 6. Run the tests
pytest -v
```




The API documentation is available at `http://localhost:5000/v1.0/docs/` when the server is running (requires admin login).

## Architecture Overview

This application follows a **layered architecture** pattern:

```
Controller  →  Service  →  Model
    ↓             ↓          ↓
  Routes     Business     SQLAlchemy
  (REST)      Logic        ORM
```

### Layer Descriptions

- **Model** (`*_operations/models/` or `*_operations/*.py`): SQLAlchemy ORM models. Each model inherits from `db.Model` and `ModelBuilder`, and implements serialization methods (`serialize_list`, `serialize_fKeys`, `serialize_single`).
- **Service** (`*_operations/services/` or `*_operations/*_services.py`): Business logic. Handles data creation, queries, filtering, pagination, and validation.
- **Controller** (`*_operations/controllers/` or `*_operations/*_controller.py`): Flask-RESTX resources that define API endpoints. Handle HTTP request/response, authentication, and delegate to services.
- **Access** (`*_operations/*_access.py`): Access control checks (e.g., "does the current user's organization own this resource?").
- **DTO** (`*_operations/dto.py`): Flask-RESTX namespace and request validation models.

### Key Utilities

- **`GenerateResponse`** (`util/response_generator.py`): Standardized response format for all endpoints.
- **`Serializer`** (`util/orm_custom_serializer.py`): Handles serializing ORM objects (single, list, multi-layer joins).
- **`@roles_accepted`** (`util/decorator.py`): Requires the logged-in user to have one of the listed roles.
- **`@login_roles_allowed`** (`util/decorator.py`): Alias for `roles_accepted` — used interchangeably.
- **`get_current_org_id()`** (`util/current_organization.py`): Gets the current user's organization ID from their session.

### Directory Patterns

The codebase uses two directory patterns:

1. **Flat** (simpler — used by `brand_operations/`):
   ```
   brand_operations/
   ├── brand.py              # Model
   ├── brand_controller.py   # Controller
   ├── brand_services.py     # Service
   └── brand_access.py       # Access control
   ```

2. **Nested** (more complex — used by `product_operations/`):
   ```
   product_operations/
   ├── dto.py                # Request schemas
   ├── product_access.py     # Access control
   ├── models/
   │   └── product.py        # Model
   ├── controllers/
   │   └── product_controller.py  # Controller
   └── services/
       └── product_services.py    # Service
   ```

### Data Model Hierarchy

```
Organization
  └── Brand
       └── Product
            └── Instance
                 └── InstanceGroup (M2M with Instance via weighted association)
                      └── ScanGroup
                           └── ScanResult
```

### Test Conventions

- Tests use `pytest` with fixtures defined in `conftest.py`.
- The `app` fixture creates a fresh database for each test.
- Pre-authenticated fixtures: `as_super_admin`, `as_first_user`, `as_org_admin`, `as_org_read_only`.
- Test data is seeded via `tests/database/constructor.py` (3 organizations, users, brands, products, instances, scan groups).

## Test Users

| Email | Password | Role | Organization |
|-------|----------|------|-------------|
| admin@truemedinc.com | password | admin | None (super admin) |
| hemmo.latvala@truemedinc.com | password | admin | TrueMed |
| customer.admin@truemedinc.com | password | organization_admin | Customer Org 1 |
| customer.readonly@truemedinc.com | password | organization_read_only | Customer Org 1 |
| customer2.admin@truemedinc.com | password | organization_admin | Customer Org 2 |
| customer2.readonly@truemedinc.com | password | organization_read_only | Customer Org 2 |

Good luck! 🚀
