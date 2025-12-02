# Vixa Smart Document Verification System

A Django-based backend system for intelligent document processing and verification using Google Document AI.

## Features

- 🔐 **JWT Authentication** - Secure user registration and login
- 📄 **Document Upload** - Support for PDF, PNG, JPG, JPEG, TIFF files
- 🤖 **AI Processing** - Automatic document processing with Google Document AI
- ✅ **Verification** - Intelligent document verification with confidence scores
- 📊 **Data Extraction** - Extract text, entities, and key-value pairs from documents
- 📚 **API Documentation** - Interactive Swagger/ReDoc documentation

## Tech Stack

- **Django 5.0** - Web framework
- **Django REST Framework** - API framework
- **Google Document AI** - Document processing and OCR
- **SQLite** - Database (development)
- **JWT** - Authentication
- **Swagger/OpenAPI** - API documentation

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your Google Cloud credentials:
- `GOOGLE_APPLICATION_CREDENTIALS` - Path to your service account JSON file
- `GOOGLE_CLOUD_PROJECT_ID` - Your Google Cloud project ID
- `DOCUMENT_AI_PROCESSOR_ID` - Your Document AI processor ID

### 3. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication

- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login and get JWT tokens
- `POST /api/auth/refresh/` - Refresh access token
- `GET /api/auth/me/` - Get current user details

### Documents

- `POST /api/documents/upload/` - Upload document
- `GET /api/documents/` - List all documents (with filters)
- `GET /api/documents/{id}/` - Get document details
- `POST /api/documents/{id}/process/` - Manually trigger processing
- `GET /api/documents/{id}/extracted-data/` - Get extracted data
- `GET /api/documents/{id}/verification/` - Get verification results
- `DELETE /api/documents/{id}/` - Delete document

### Documentation

- `/swagger/` - Swagger UI
- `/redoc/` - ReDoc UI
- `/swagger.json` - OpenAPI JSON schema

## Usage Example

### 1. Register a User

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123",
    "password2": "securepass123"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'
```

Response will include `access` and `refresh` tokens.

### 3. Upload Document

```bash
curl -X POST http://localhost:8000/api/documents/upload/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/document.pdf"
```

The document will be automatically processed with Google Document AI.

### 4. Get Extracted Data

```bash
curl -X GET http://localhost:8000/api/documents/{document_id}/extracted-data/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Project Structure

```
vixa-backend/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   ├── settings.py       # Django settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py
├── apps/
│   ├── authentication/
│   │   ├── models.py    # User model
│   │   ├── serializers.py
│   │   ├── views.py     # Auth endpoints
│   │   └── urls.py
│   └── documents/
│       ├── models.py    # Document models
│       ├── serializers.py
│       ├── views.py     # Document endpoints
│       ├── services.py  # Document AI integration
│       ├── utils.py     # Helper functions
│       └── urls.py
└── media/
    └── documents/       # Uploaded files
```

## Google Cloud Setup

1. Create a Google Cloud project
2. Enable Document AI API
3. Create a Document AI processor (Form Parser, ID Processor, etc.)
4. Create a service account and download the JSON key
5. Update `.env` with your credentials

## Admin Panel

Access the Django admin panel at `http://localhost:8000/admin/` to:
- Manage users
- View uploaded documents
- Check extracted data
- Review verification results

## Development Notes

- File uploads are limited to 10MB by default (configurable in `.env`)
- Supported file types: PDF, PNG, JPG, JPEG, TIFF
- Documents are automatically processed on upload
- SQLite is used for development (switch to PostgreSQL for production)
- Media files are stored locally (consider cloud storage for production)

## License

MIT License
