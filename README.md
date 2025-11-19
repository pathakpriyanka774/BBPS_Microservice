# BBPS Payment Gateway Microservice

A microservice for integrating with the Bharat Bill Payment System (BBPS) API, providing bill fetch and payment processing capabilities.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Development](#development)
- [Migration Guide](#migration-guide)

## Features

- **Biller Management**: Manage BBPS billers and categories
- **Bank Integration**: Support for multiple banks and IFSC lookups
- **Bill Fetching**: Fetch bill details from BBPS API
- **Payment Processing**: Process bill payments through BBPS
- **MDM Management**: Master Data Management for billers
- **Secure Communication**: Encrypted API communication with BBPS
- **Comprehensive Logging**: Structured logging for all operations
- **Error Handling**: Consistent error responses across the API

## Project Structure

```
BBPSmicroService/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Application entry point (NEW)
│   ├── main_new.py                # Reorganized main (use this)
│   │
│   ├── core/                      # Core configuration
│   │   ├── __init__.py
│   │   ├── database.py            # Database connection (UPDATED)
│   │   ├── settings.py            # Application settings (UPDATED)
│   │   └── logging.py             # Logging configuration (NEW)
│   │
│   ├── models/                    # Database models
│   │   ├── __init__.py
│   │   └── models.py              # SQLAlchemy models
│   │
│   ├── schemas/                   # Pydantic schemas
│   │   ├── __init__.py
│   │   └── schemas.py             # Request/Response schemas (UPDATED)
│   │
│   ├── routers/                   # API route handlers (NEW)
│   │   ├── __init__.py
│   │   ├── billers.py             # Biller endpoints
│   │   ├── banks.py               # Bank endpoints
│   │   └── admin.py               # Admin endpoints
│   │
│   ├── services/                  # Business logic layer (NEW)
│   │   ├── __init__.py
│   │   ├── biller_service.py      # Biller business logic
│   │   ├── bank_service.py        # Bank business logic
│   │   └── bbps_api_service.py    # BBPS API integration
│   │
│   ├── middleware/                # Custom middleware (NEW)
│   │   ├── __init__.py
│   │   ├── error_handler.py       # Global error handling
│   │   └── logging_middleware.py  # Request/Response logging
│   │
│   ├── exceptions/                # Custom exceptions (NEW)
│   │   ├── __init__.py
│   │   └── base.py                # Exception classes
│   │
│   └── utils/                     # Utility functions
│       └── utils.py               # Encryption, parsing, etc.
│
├── logs/                          # Application logs (auto-created)
├── .env                           # Environment variables (create from .env.example)
├── .env.example                   # Environment template (NEW)
├── .gitignore                     # Git ignore rules (UPDATED)
├── requirements.txt               # Python dependencies
└── README.md                      # This file (NEW)
```

## Installation

### Prerequisites

- Python 3.8+
- MSSQL Server
- ODBC Driver 17 for SQL Server

### Steps

1. **Clone the repository**:
   ```bash
   cd BBPSmicroService
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv bbpsenv
   source bbpsenv/bin/activate  # On Windows: bbpsenv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your actual credentials
   ```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Database Configuration
DB_HOST=your_db_host
DB_PORT=15345
DB_NAME=bbpstest
DB_USERNAME=your_username
DB_PASSWORD=your_password

# BBPS API Configuration
BBPS_BASE_URL=https://api.bbps.com/v1
BBPS_AGENT_ID=your_agent_id
ACCESS_CODE=your_access_code
INSTITUTE_ID=your_institute_id
CCA_ENCRYPTION_KEY=your_encryption_key

# Application Configuration
DEBUG=False
LOG_LEVEL=INFO
```

**⚠️ IMPORTANT**: Never commit `.env` file to version control!

### Database Setup

1. Ensure MSSQL Server is running
2. Create database: `bbpstest`
3. Run migrations (if using Alembic) or let SQLAlchemy create tables

## Running the Application

### Development Mode

```bash
# Using the new organized structure
uvicorn app.main_new:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
# Set DEBUG=False in .env first
uvicorn app.main_new:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Python directly

```bash
python -m app.main_new
```

## API Documentation

Once the application is running, access:

- **Swagger UI**: http://localhost:8000/docs (dev mode only)
- **ReDoc**: http://localhost:8000/redoc (dev mode only)

### Key Endpoints

#### Billers

- `GET /api/v1/billers/` - Get all billers
- `POST /api/v1/billers/info` - Get biller by ID
- `POST /api/v1/billers/mdm` - Get biller MDM
- `GET /api/v1/billers/by-category/` - Get billers by category
- `GET /api/v1/billers/categories/` - Get all categories

#### Banks

- `GET /api/v1/banks/` - Get all banks
- `POST /api/v1/banks/branches` - Get bank branches
- `GET /api/v1/banks/search/branches` - Search branches

#### Admin

- `POST /api/v1/admin/upload-billers/` - Upload billers from Excel
- `GET /api/v1/admin/health` - Health check
- `GET /api/v1/admin/stats` - Database statistics

## Development

### Code Organization

#### Services (Business Logic)

All business logic is in the `services/` directory:

```python
from app.services.biller_service import biller_service

# Use in routers
billers = biller_service.get_all_billers(db)
```

#### Routers (API Endpoints)

API endpoints are organized by domain in `routers/`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/billers", tags=["Billers"])

@router.get("/")
def get_billers():
    ...
```

#### Error Handling

Use custom exceptions for consistent error responses:

```python
from app.exceptions import BillerNotFoundException

raise BillerNotFoundException(biller_id)
```

### Logging

```python
import logging

logger = logging.getLogger(__name__)
logger.info("Operation completed")
logger.error("Error occurred", exc_info=True)
```

Logs are written to:
- Console (stdout)
- `logs/app.log` (all logs)
- `logs/error.log` (errors only)

## Migration Guide

### From Old Structure to New

**Old `main.py` (1223 lines)**:
- All routes in one file
- Hardcoded credentials
- Mixed business logic and routes

**New Structure**:
- Routes organized by domain
- Business logic in services
- Configuration via environment variables
- Comprehensive error handling and logging

### Transition Steps

1. **Update imports**:
   ```python
   # Old
   from app.models import models

   # New
   from app.models import models  # (same)
   from app.services.biller_service import biller_service
   ```

2. **Use new main.py**:
   ```bash
   # Use main_new.py instead of main.py
   uvicorn app.main_new:app --reload
   ```

3. **Set environment variables**:
   - Create `.env` from `.env.example`
   - Remove hardcoded credentials

4. **Update endpoint URLs**:
   - Old: `/billers/`
   - New: `/api/v1/billers/`

### Breaking Changes

1. **API Prefix**: All endpoints now have `/api/v1` prefix
2. **Environment Variables**: Database credentials must be in `.env`
3. **Error Responses**: Standardized error format with `success` field

## Security Considerations

1. **Never commit `.env` file**
2. **Use strong SECRET_KEY** for JWT tokens
3. **Enable SSL verification** in production (update `bbps_api_service.py`)
4. **Implement authentication** for production use
5. **Review CORS settings** for your domain

## Troubleshooting

### Database Connection Issues

```
Error: Unable to connect to database
```

**Solution**: Check `.env` file has correct DB credentials

### Import Errors

```
ImportError: cannot import name 'settings'
```

**Solution**: Ensure you're running from project root and virtual environment is activated

### SSL Warnings

```
InsecureRequestWarning: Unverified HTTPS request
```

**Note**: SSL verification is disabled for BBPS API calls. Enable in production by setting `verify=True` in `bbps_api_service.py`

## Contributing

1. Follow the existing code structure
2. Add logging to new features
3. Use type hints
4. Write docstrings for functions
5. Handle errors with custom exceptions

## License

[Your License Here]

## Support

For issues and questions:
- Create an issue in the repository
- Contact: [Your Contact Info]

---

**Note**: This is a reorganized version of the BBPS microservice with improved structure, security, and maintainability.
