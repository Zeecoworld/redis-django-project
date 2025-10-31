# Age Prediction API

A Django-based web application that predicts a person's age based on their first name using the [Agify.io API](https://agify.io/). The application features intelligent caching to improve performance and reduce API calls.

## Features

- 🎯 Age prediction based on first names
- ⚡ Redis/Memory caching for improved performance
- 🔄 Automatic cache management with 1-hour TTL
- 🌐 RESTful API with JSON responses
- 📝 Simple web interface
- ✅ Comprehensive unit tests
- 🔒 Input validation and error handling

## Technology Stack

- **Framework:** Django 4.x / 5.x
- **Language:** Python 3.8+
- **External API:** Agify.io
- **Caching:** Django Cache Framework
- **HTTP Client:** requests library

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository:**
```bash
git clone <repository-url>
cd age-prediction-api
```

2. **Create and activate virtual environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure Django settings:**

Add to your `settings.py`:
```python
# Caching configuration (choose one)

# Option 1: Memory cache (development)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Option 2: Redis cache (production - requires redis-py)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

5. **Run migrations:**
```bash
python manage.py migrate
```

6. **Create superuser (optional):**
```bash
python manage.py createsuperuser
```

7. **Run the development server:**
```bash
python manage.py runserver
```

The application will be available at `http://localhost:8000/`


## API Documentation

### Endpoints

#### 1. GET `/`
Returns the HTML form for age prediction.

**Response:**
- HTML page with input form

---

#### 2. POST `/`
Predicts age based on provided name.

**Request Body:**
```
Content-Type: application/x-www-form-urlencoded

name=Michael
```

**Success Response (200):**
```json
{
  "name": "Michael",
  "age": 70,
  "count": 233482,
  "cached": false
}
```

**Error Responses:**

*400 Bad Request - Missing/Empty Name:*
```json
{
  "error": "Name is required"
}
```

*404 Not Found - No Data Available:*
```json
{
  "error": "No age prediction available for name: Zzxxyy"
}
```

*500 Internal Server Error - API Failure:*
```json
{
  "error": "Failed to fetch age prediction: Connection timeout"
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The name that was queried |
| `age` | integer | Predicted age |
| `count` | integer | Number of data records used for prediction |
| `cached` | boolean | Whether result was returned from cache |

## Usage Examples

### Using cURL

```bash
# Predict age for a name
curl -X POST http://localhost:8000/ \
  -d "name=Sarah"

# Response
{
  "name": "Sarah",
  "age": 65,
  "count": 180523,
  "cached": false
}
```

### Using Python requests

```python
import requests

response = requests.post(
    'http://localhost:8000/',
    data={'name': 'John'}
)

data = response.json()
print(f"{data['name']} is predicted to be {data['age']} years old")
```



## Caching Strategy

- **Cache Key Format:** `age_{name_lowercase}`
- **TTL (Time to Live):** 3600 seconds (1 hour)
- **Cache Invalidation:** Automatic after TTL expires
- **Case Sensitivity:** Cache is case-insensitive (Michael = MICHAEL = michael)

### Cache Behavior

1. First request for a name → API call → Cache result
2. Subsequent requests → Return cached result (no API call)
3. After 1 hour → Cache expires → Next request makes new API call

## Testing

### Run All Tests

```bash
python manage.py test
```

### Run with Verbose Output

```bash
python manage.py test -v 2
```

### Run Specific Test Class

```bash
python manage.py test yourapp.tests.PredictAgeViewTests
```

### Run with Coverage

```bash
# Install coverage
pip install coverage

# Run tests with coverage
coverage run --source='.' manage.py test

# View coverage report
coverage report

# Generate HTML coverage report
coverage html
```

### Test Coverage

The test suite includes:
- ✅ GET request handling
- ✅ POST request validation
- ✅ Successful age predictions
- ✅ Caching mechanism
- ✅ Error handling (empty names, API failures)
- ✅ HTTP method restrictions
- ✅ Edge cases

## REST Client Testing

A REST Client HTTP file is provided for manual API testing:

1. Install [REST Client extension](https://marketplace.visualstudio.com/items?itemName=humao.rest-client) for VS Code
2. Open `api-tests.http`
3. Click "Send Request" above any test case
4. View response in the panel

## Configuration

### Environment Variables (Optional)

Create a `.env` file for configuration:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
CACHE_TIMEOUT=3600
API_TIMEOUT=5
```

### Cache Configuration Options

Adjust cache timeout in `views.py`:

```python
# Change from 3600 seconds (1 hour) to desired value
cache.set(cache_key, cache_data, timeout=7200)  # 2 hours
```

## Error Handling

The application handles various error scenarios:

1. **Empty/Missing Name:** Returns 400 with error message
2. **API Connection Issues:** Returns 500 with error details
3. **No Age Data Available:** Returns 404 with informative message
4. **Invalid HTTP Methods:** Returns 405 Method Not Allowed

## Performance Considerations

- **Caching:** Reduces API calls by 90%+ for popular names
- **Timeout:** 5-second timeout prevents hanging requests
- **Rate Limiting:** Agify.io free tier allows 1000 requests/day
- **Connection Pooling:** Reuses HTTP connections via requests library

## Limitations

- **API Rate Limits:** Free tier limited to 1000 requests/day
- **Name Accuracy:** Predictions based on statistical data
- **Single Names Only:** Works best with first names
- **No Authentication:** Public endpoint (add auth for production)

## Production Deployment

### Checklist

- [ ] Set `DEBUG = False` in settings
- [ ] Configure Redis for caching
- [ ] Set up proper `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use production WSGI server (Gunicorn, uWSGI)
- [ ] Set up HTTPS/SSL
- [ ] Configure static files serving
- [ ] Set up monitoring and logging
- [ ] Implement rate limiting
- [ ] Add authentication if needed

### Example Gunicorn Command

```bash
gunicorn yourproject.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

## Dependencies

```txt
Django>=4.0
requests>=2.28.0
redis>=4.5.0  # Optional, for Redis caching
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

