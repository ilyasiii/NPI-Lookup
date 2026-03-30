# NPI Lookup System 🏥

A comprehensive healthcare provider lookup system that provides both a REST API and an interactive web interface for searching the National Provider Identifier (NPI) Registry. Built with Django REST Framework and Streamlit.

## 🏥 What is NPI?

The **National Provider Identifier (NPI)** is a unique 10-digit identification number issued to healthcare providers in the United States by the Centers for Medicare and Medicaid Services (CMS). The NPI is used to identify healthcare providers in standard transactions, such as:

- Health care claims submissions
- Benefit eligibility inquiries
- Referrals and authorizations
- Electronic health records

**Key Points:**
- Every healthcare provider (individual or organization) who conducts HIPAA-covered transactions must have an NPI
- The NPI is permanent and remains with the provider regardless of job or location changes
- Individual practitioners (NPI-1) and healthcare organizations (NPI-2) each have unique NPIs
- The NPI Registry is publicly accessible and contains information about healthcare providers' specialties, practice locations, and credentials

This system provides an easy-to-use interface to search and retrieve information from the official CMS NPI Registry.

## 📋 Table of Contents

- [What is NPI?](#what-is-npi)
- [Overview](#overview)
- [Features](#features)
- [Technologies](#technologies)
- [Installation](#installation)
- [Usage](#usage)
  - [REST API](#rest-api)
  - [Streamlit Web Interface](#streamlit-web-interface)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [License](#license)

## 🔍 Overview

The NPI Lookup System is a dual-interface application that allows users to search for healthcare providers and organizations using the official CMS NPI Registry API. It offers:

1. **REST API** - A Django-based REST API for programmatic access
2. **Web Interface** - A Streamlit-based interactive dashboard for user-friendly searches

## ✨ Features

### REST API Features
- ✅ Search providers by 10-digit NPI number
- ✅ Search providers by name (first, middle, last)
- ✅ Search organizations by name
- ✅ JSON-based request/response format
- ✅ Comprehensive error handling
- ✅ Exact name matching for precise results
- ✅ RESTful API design

### Streamlit Web Interface Features
- 🎨 Modern, responsive UI with gradient styling
- 🔎 Three search modes: NPI Number, Provider Name, Organization Name
- 📊 Detailed provider information display
- 📋 Multiple results handling with selection interface
- 📥 Export to CSV functionality
- 🎯 Real-time validation and error feedback
- 📱 Mobile-friendly responsive design

## 🛠️ Technologies

- **Backend Framework**: Django 5.2.5
- **API Framework**: Django REST Framework 3.16.1
- **Frontend**: Streamlit 1.28.0+
- **HTTP Client**: Requests 2.31.0+
- **Data Processing**: Pandas 1.5.0+
- **External API**: CMS NPI Registry API v2.1
- **Database**: SQLite (default)

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for cloning the repository)

### Setup Instructions

1. **Navigate to the project directory**
   ```bash
   cd NPI-automation
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create a superuser** (optional, for Django admin access)
   ```bash
   python manage.py createsuperuser
   ```

## 🚀 Usage

### REST API

1. **Start the Django development server**
   ```bash
   python manage.py runserver
   ```

2. **Access the API**
   - API Information: http://127.0.0.1:8000/api/
   - Django Admin: http://127.0.0.1:8000/admin/

### Streamlit Web Interface

1. **Launch the Streamlit app**
   ```bash
   streamlit run streamlit_new.py
   ```

2. **Access the web interface**
   - The app will automatically open in your default browser
   - Default URL: http://localhost:8501

3. **Using the Interface**
   - Select a search type from the tabs
   - Enter search criteria
   - Click "Search" to retrieve results
   - View detailed provider information
   - Export results to CSV if multiple providers found

## 📚 API Documentation

### Base URL
```
http://127.0.0.1:8000/api/
```

### Endpoints

#### 1. Get API Information
```http
GET /api/
```

**Response:**
```json
{
  "message": "NPI Lookup API - Simplified Version with JSON Body",
  "version": "2.1",
  "endpoints": {
    "api_info": "GET /api/",
    "provider_lookup": "POST /api/provider/",
    "organization_lookup": "POST /api/organization/"
  }
}
```

#### 2. Provider Lookup
```http
POST /api/provider/
Content-Type: application/json
```

**Search by NPI Number:**
```json
{
  "npi_number": "1234567890"
}
```

**Search by Name:**
```json
{
  "first_name": "John",
  "last_name": "Smith",
  "middle_name": "Michael"  // optional
}
```

**Success Response:**
```json
{
  "success": true,
  "search_type": "npi_number",
  "data": {
    "number": "1234567890",
    "enumeration_type": "NPI-1",
    "basic": {
      "first_name": "John",
      "last_name": "Smith",
      "credential": "MD",
      "status": "A"
    },
    "addresses": [...],
    "taxonomies": [...]
  },
  "search_params": {
    "npi_number": "1234567890"
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "No provider found with NPI number: 1234567890"
}
```

#### 3. Organization Lookup
```http
POST /api/organization/
Content-Type: application/json
```

**Request Body:**
```json
{
  "organization_name": "Mayo Clinic"
}
```

**Success Response:**
```json
{
  "success": true,
  "search_type": "organization",
  "count": 5,
  "data": [
    {
      "number": "1234567890",
      "enumeration_type": "NPI-2",
      "basic": {
        "organization_name": "Mayo Clinic",
        "status": "A"
      },
      "addresses": [...],
      "taxonomies": [...]
    }
  ],
  "search_params": {
    "organization_name": "Mayo Clinic"
  }
}
```

### cURL Examples

**Provider by NPI:**
```bash
curl -X POST http://127.0.0.1:8000/api/provider/ \
     -H "Content-Type: application/json" \
     -d "{\"npi_number\": \"1234567890\"}"
```

**Provider by Name:**
```bash
curl -X POST http://127.0.0.1:8000/api/provider/ \
     -H "Content-Type: application/json" \
     -d "{\"first_name\": \"John\", \"last_name\": \"Smith\"}"
```

**Organization:**
```bash
curl -X POST http://127.0.0.1:8000/api/organization/ \
     -H "Content-Type: application/json" \
     -d "{\"organization_name\": \"Mayo Clinic\"}"
```

### Python Requests Examples

```python
import requests

# Provider by NPI
response = requests.post(
    'http://127.0.0.1:8000/api/provider/',
    json={'npi_number': '1234567890'}
)
print(response.json())

# Provider by Name
response = requests.post(
    'http://127.0.0.1:8000/api/provider/',
    json={
        'first_name': 'John',
        'last_name': 'Smith',
        'middle_name': 'Michael'
    }
)
print(response.json())

# Organization
response = requests.post(
    'http://127.0.0.1:8000/api/organization/',
    json={'organization_name': 'Mayo Clinic'}
)
print(response.json())
```

## 📁 Project Structure

```
NPI-automation/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── streamlit_new.py         # Streamlit web interface
├── a.py                     # Core NPI lookup functions
├── db.sqlite3               # SQLite database
├── API_JSON_BODY_README.md  # Additional API documentation
├── README.md                # This file
├── npi_api/                 # Django project settings
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration
│   └── asgi.py              # ASGI configuration
└── npi_lookup/              # Main Django app
    ├── __init__.py
    ├── admin.py             # Django admin configuration
    ├── apps.py              # App configuration
    ├── models.py            # Database models
    ├── views.py             # API views/endpoints
    ├── urls.py              # App URL patterns
    ├── npi_service.py       # NPI service layer
    └── migrations/          # Database migrations
```

## ⚙️ Configuration

### Django Settings

Key settings in `npi_api/settings.py`:

- **DEBUG**: Set to `False` in production
- **ALLOWED_HOSTS**: Add your domain names for production
- **SECRET_KEY**: Change to a secure random key in production
- **DATABASES**: Configure for production database if needed

### Environment Variables (Production)

For production deployment, consider using environment variables:

```python
import os

SECRET_KEY = os.environ.get('SECRET_KEY', 'your-default-secret-key')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost').split(',')
```

## 🔒 Security Notes

⚠️ **Important for Production:**

1. Change the `SECRET_KEY` in `settings.py`
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS` with your domain
4. Use environment variables for sensitive data
5. Enable HTTPS
6. Configure CORS properly if using from different domains
7. Implement rate limiting for API endpoints

## 🧪 Testing

Run Django tests:
```bash
python manage.py test npi_lookup
```

## 📝 API Response Fields

### Provider Fields
- `number`: 10-digit NPI number
- `enumeration_type`: NPI-1 (Individual) or NPI-2 (Organization)
- `basic`: Basic provider information
  - `first_name`, `last_name`, `middle_name` (for individuals)
  - `organization_name` (for organizations)
  - `credential`: Professional credentials
  - `status`: A (Active) or D (Deactivated)
- `addresses`: Array of practice and mailing addresses
- `taxonomies`: Array of specialty/taxonomy codes
- `identifiers`: Other identifiers (licenses, etc.)

## 🐛 Troubleshooting

### Common Issues

**Port Already in Use:**
```bash
# Django
python manage.py runserver 8001

# Streamlit
streamlit run streamlit_new.py --server.port 8502
```

**Module Import Errors:**
```bash
pip install -r requirements.txt --upgrade
```

**Database Issues:**
```bash
python manage.py migrate
python manage.py makemigrations
```

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Author

Muhammad Ilyas

## 🙏 Acknowledgments

- CMS NPI Registry API for providing the healthcare provider data
- Django and Django REST Framework communities
- Streamlit for the amazing web framework

---

**Note**: This application uses the public CMS NPI Registry API. Please refer to their terms of service and rate limiting policies when using this application in production.
