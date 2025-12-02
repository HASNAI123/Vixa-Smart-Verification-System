# Vixa Smart Document Verification System - Quick Start Guide

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Google Cloud Credentials
Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

Edit `.env` and add your Google Cloud credentials:
```env
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/service-account-key.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id
DOCUMENT_AI_PROCESSOR_ID=your-processor-id
```

### 3. Run Migrations (Already Done ✅)
```bash
python manage.py migrate
```

### 4. Create Superuser
```bash
python manage.py createsuperuser
```

### 5. Start Server
```bash
python manage.py runserver
```

## 📚 API Endpoints Reference

### Base URL
```
http://localhost:8000
```

### Authentication Endpoints

#### Register User
```bash
POST /api/auth/register/
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!"
}
```

#### Login
```bash
POST /api/auth/login/
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePass123!"
}

Response:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Refresh Token
```bash
POST /api/auth/refresh/
Content-Type: application/json

{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Get Current User
```bash
GET /api/auth/me/
Authorization: Bearer <access_token>
```

### Document Endpoints

#### Upload Document (Auto-processes)
```bash
POST /api/documents/upload/
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: <binary_file>
```

#### List Documents
```bash
GET /api/documents/
Authorization: Bearer <access_token>

# With filters:
GET /api/documents/?status=VERIFIED
GET /api/documents/?file_type=pdf
GET /api/documents/?search=invoice
```

#### Get Document Details
```bash
GET /api/documents/{document_id}/
Authorization: Bearer <access_token>
```

#### Manually Process Document
```bash
POST /api/documents/{document_id}/process/
Authorization: Bearer <access_token>
```

#### Get Extracted Data
```bash
GET /api/documents/{document_id}/extracted-data/
Authorization: Bearer <access_token>

Response:
{
  "id": "uuid",
  "raw_text": "Extracted text...",
  "entities": [...],
  "extracted_fields": {...},
  "confidence_score": 0.95
}
```

#### Get Verification Results
```bash
GET /api/documents/{document_id}/verification/
Authorization: Bearer <access_token>

Response:
[
  {
    "id": "uuid",
    "verification_type": "GENERAL",
    "is_verified": true,
    "confidence_score": 0.95,
    "verification_details": {...}
  }
]
```

#### Delete Document
```bash
DELETE /api/documents/{document_id}/
Authorization: Bearer <access_token>
```

## 🔧 Admin Panel

Access at: `http://localhost:8000/admin/`

Login with your superuser credentials to:
- Manage users
- View all documents
- Check extracted data
- Review verification results

## 📖 API Documentation

### Swagger UI (Interactive)
```
http://localhost:8000/swagger/
```
- Test endpoints directly
- View request/response schemas
- JWT authentication support

### ReDoc (Clean Documentation)
```
http://localhost:8000/redoc/
```
- Readable API documentation
- Organized by endpoints
- Schema definitions

## 📁 Supported File Types

- PDF (`.pdf`)
- PNG (`.png`)
- JPEG (`.jpg`, `.jpeg`)
- TIFF (`.tiff`, `.tif`)

**Max file size**: 10MB (configurable in `.env`)

## 🔑 Document Status Flow

```
UPLOADED → PROCESSING → VERIFIED/FAILED
```

- **UPLOADED**: Document uploaded, waiting for processing
- **PROCESSING**: Currently being processed by Document AI
- **VERIFIED**: Successfully processed and verified
- **FAILED**: Processing or verification failed

## 💡 Tips

1. **Automatic Processing**: Documents are automatically processed when uploaded via `/upload/` endpoint
2. **Manual Processing**: Use `/process/` endpoint to re-process a document
3. **Filters**: Use query parameters to filter documents by status, type, or search by filename
4. **Pagination**: Results are paginated (20 items per page)
5. **JWT Tokens**: Access tokens expire after 60 minutes, use refresh token to get new access token

## 🐛 Troubleshooting

### Google Cloud Not Configured
If you see "Document AI not configured" errors:
1. Create a Google Cloud project
2. Enable Document AI API
3. Create a processor
4. Download service account key
5. Update `.env` file with credentials

### File Upload Errors
- Check file size (max 10MB)
- Verify file type is supported
- Ensure you're authenticated (JWT token)

### Authentication Errors
- Verify token is included in Authorization header
- Check token hasn't expired
- Use refresh endpoint to get new access token

## 📞 Next Steps

1. ✅ Create superuser: `python manage.py createsuperuser`
2. ✅ Start server: `python manage.py runserver`
3. ✅ Visit Swagger docs: `http://localhost:8000/swagger/`
4. ✅ Configure Google Cloud credentials in `.env`
5. ✅ Test document upload and processing

## 🎉 You're Ready!

The backend is fully functional and ready to use. Just add your Google Cloud credentials to enable Document AI processing.
