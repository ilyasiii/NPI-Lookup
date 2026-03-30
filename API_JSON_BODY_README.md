# NPI Lookup API - JSON Body Version

A Django REST API for looking up healthcare providers and organizations using the NPI (National Provider Identifier) Registry.

## Version 2.1 - JSON Request Body

This API uses **POST requests with JSON request bodies** instead of query parameters:
1. **Provider Lookup** - Search by NPI number OR name (POST with JSON body)
2. **Organization Lookup** - Search by organization name (POST with JSON body)

## Quick Start

1. **Start the server:**
   ```bash
   python manage.py runserver
   ```

2. **Access the API info:**
   ```
   GET http://127.0.0.1:8000/api/
   ```

## API Endpoints

### 1. API Information
```
GET /api/
```
Returns API information, available endpoints, and usage examples.

### 2. Provider Lookup
```
POST /api/provider/
Content-Type: application/json
```

**JSON Body for NPI Search:**
```json
{
    "npi_number": "1234567890"
}
```

**JSON Body for Name Search:**
```json
{
    "first_name": "John",
    "last_name": "Smith"
}
```

**JSON Body for Full Name Search:**
```json
{
    "first_name": "John",
    "middle_name": "Michael", 
    "last_name": "Smith"
}
```

### 3. Organization Lookup
```
POST /api/organization/
Content-Type: application/json
```

**JSON Body:**
```json
{
    "organization_name": "Mayo Clinic"
}
```

## Usage Examples

### cURL Examples

**Provider by NPI:**
```bash
curl -X POST http://127.0.0.1:8000/api/provider/ \
     -H "Content-Type: application/json" \
     -d '{"npi_number": "1234567890"}'
```

**Provider by Name:**
```bash
curl -X POST http://127.0.0.1:8000/api/provider/ \
     -H "Content-Type: application/json" \
     -d '{"first_name": "John", "last_name": "Smith"}'
```

**Organization:**
```bash
curl -X POST http://127.0.0.1:8000/api/organization/ \
     -H "Content-Type: application/json" \
     -d '{"organization_name": "Mayo Clinic"}'
```

### Python Requests Examples

```python
import requests

# Provider by NPI
response = requests.post('http://127.0.0.1:8000/api/provider/', 
                        json={'npi_number': '1234567890'})

# Provider by name
response = requests.post('http://127.0.0.1:8000/api/provider/', 
                        json={'first_name': 'John', 'last_name': 'Smith'})

# Organization
response = requests.post('http://127.0.0.1:8000/api/organization/', 
                        json={'organization_name': 'Mayo Clinic'})
```

### Postman/Thunder Client Setup

1. **Method**: POST
2. **URL**: `http://127.0.0.1:8000/api/provider/` or `http://127.0.0.1:8000/api/organization/`
3. **Headers**: 
   - `Content-Type: application/json`
4. **Body**: Select "raw" → "JSON" and paste the JSON data

## Response Format

### Successful Provider Response (NPI Search)
```json
{
    "success": true,
    "search_type": "npi_number",
    "data": {
        "basic": {
            "npi": "1234567890",
            "name": "Dr. John Smith",
            "credential": "MD",
            "gender": "Male"
        },
        "addresses": [...],
        "taxonomies": [...],
        "identifiers": [...],
        "endpoints": [...],
        "other_names": [...]
    },
    "search_params": {
        "npi_number": "1234567890"
    }
}
```

### Successful Provider Response (Name Search)
```json
{
    "success": true,
    "search_type": "name",
    "data": [
        {
            "basic": {
                "npi": "1234567890",
                "name": "Dr. John Smith",
                "credential": "MD",
                "gender": "Male"
            },
            "addresses": [...],
            "taxonomies": [...],
            "identifiers": [...],
            "endpoints": [...],
            "other_names": [...]
        }
    ],
    "count": 1,
    "search_params": {
        "first_name": "John",
        "last_name": "Smith",
        "middle_name": null
    },
    "message": "Found 1 exact matches for \"John Smith\""
}
```

### Error Response
```json
{
    "success": false,
    "message": "Error description"
}
```

## Error Codes

- **400 Bad Request**: Missing or invalid parameters
- **404 Not Found**: No providers/organizations found
- **500 Internal Server Error**: Server error

## Key Changes from Query Parameter Version

### Before (Query Parameters):
```
GET /api/provider/?first_name=John&last_name=Smith
```

### After (JSON Body):
```
POST /api/provider/
Content-Type: application/json

{
    "first_name": "John",
    "last_name": "Smith"
}
```

## Benefits of JSON Body Approach

1. **Better for complex data**: Can send nested objects and arrays
2. **More secure**: Data not visible in URL/logs
3. **No URL length limits**: Can send larger payloads
4. **Cleaner structure**: Better organization of request data
5. **Standard REST practice**: POST for data submission

## Testing

Run the test script to verify all endpoints:

```bash
python test_json_body_api.py
```

## Dependencies

- Django 5.2.5
- Django REST Framework 3.16.1
- requests (for API calls to NPI Registry)

## Notes

- Uses **POST** method with **JSON request bodies**
- All searches perform exact matching for accuracy
- NPI numbers must be exactly 10 digits
- Organization names are matched exactly (case-insensitive)
- Provider names are matched exactly with support for middle names
- Content-Type header must be `application/json`
