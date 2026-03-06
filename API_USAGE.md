# Opportunity Scout API - Usage Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server

```bash
python run_server.py
```

Or directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## API Endpoints

### 1. Get Available Sources

**GET** `/api/sources`

Get available scraping sources for a specific opportunity type and region.

**Query Parameters:**
- `opportunity_type` (required): `jobs`, `hackathons`, `competitions`, `opensource`, `events`
- `region` (optional): `tunisia`, `uae`, `saudi`, `gcc`, `maghreb`, `europe`, `global`

**Example:**

```bash
curl "http://localhost:8000/api/sources?opportunity_type=jobs&region=tunisia"
```

**Response:**

```json
{
  "opportunity_type": "jobs",
  "region": "tunisia",
  "available_sources": ["bayt", "tanitjobs", "emploi_tn", "aneti", "keejob"]
}
```

---

### 2. Scrape Opportunities

**POST** `/api/scrape`

Scrape opportunities based on type, region, sources, and filters.

**Request Body:**

```json
{
  "opportunity_type": "jobs",
  "region": "tunisia",
  "sources": ["bayt", "tanitjobs"],
  "keyword": "developer",
  "max_results": 20
}
```

**Parameters:**
- `opportunity_type` (required): Type of opportunity
- `region` (optional): Target region (default: "all")
- `sources` (optional): Specific sources to use (default: all available for region)
- `keyword` (optional): Search keyword (default: "developer")
- `max_results` (optional): Max results per source (1-100, default: 20)

**Example:**

```bash
curl -X POST "http://localhost:8000/api/scrape" \
  -H "Content-Type: application/json" \
  -d '{
    "opportunity_type": "jobs",
    "region": "tunisia",
    "keyword": "python developer",
    "max_results": 30
  }'
```

**Response:**

```json
{
  "success": true,
  "count": 45,
  "opportunities": [
    {
      "source": "Bayt_Tunisia",
      "title": "Python Developer",
      "company": "Tech Company",
      "location": "Tunis",
      "country": "Tunisia",
      "experience_level": "Entry Level",
      "skills": "python,django,rest",
      "job_type": "Full-time",
      "url": "https://...",
      "scraped_at": "2026-02-28T10:30:00"
    }
  ],
  "metadata": {
    "opportunity_type": "jobs",
    "region": "tunisia",
    "keyword": "python developer",
    "sources_used": ["bayt", "tanitjobs", "emploi_tn"],
    "scraped_at": "2026-02-28T10:30:00"
  }
}
```

---

### 3. Scrape with Filters

**POST** `/api/scrape/filter`

Scrape and apply advanced filters.

**Request Body:**

```json
{
  "scrape_request": {
    "opportunity_type": "jobs",
    "region": "gcc",
    "keyword": "iot engineer",
    "max_results": 50
  },
  "filter_request": {
    "skills": ["iot", "python", "embedded"],
    "locations": ["UAE", "Saudi Arabia"],
    "entry_level_only": true
  }
}
```

---

## Usage Examples

### Example 1: Scrape Tunisia Jobs

```python
import requests

url = "http://localhost:8000/api/scrape"
payload = {
    "opportunity_type": "jobs",
    "region": "tunisia",
    "keyword": "informatique",
    "max_results": 30
}

response = requests.post(url, json=payload)
data = response.json()

print(f"Found {data['count']} opportunities")
for opp in data['opportunities'][:5]:
    print(f"- {opp['title']} at {opp['company']}")
```

### Example 2: Scrape GCC Jobs from Specific Sources

```python
payload = {
    "opportunity_type": "jobs",
    "region": "gcc",
    "sources": ["bayt", "gulftalent"],
    "keyword": "software engineer",
    "max_results": 50
}

response = requests.post(url, json=payload)
```

### Example 3: Scrape Hackathons

```python
payload = {
    "opportunity_type": "hackathons",
    "region": "global",
    "keyword": "ai",
    "max_results": 20
}

response = requests.post(url, json=payload)
```

### Example 4: Scrape Open Source Projects

```python
payload = {
    "opportunity_type": "opensource",
    "region": "global",
    "keyword": "iot",
    "max_results": 30
}

response = requests.post(url, json=payload)
```

### Example 5: Scrape Competitions

```python
payload = {
    "opportunity_type": "competitions",
    "region": "global",
    "max_results": 20
}

response = requests.post(url, json=payload)
```

---

## Supported Configurations

### Jobs

| Region | Available Sources |
|--------|-------------------|
| tunisia | bayt, tanitjobs, emploi_tn, aneti, keejob |
| morocco | bayt |
| algeria | bayt |
| uae | bayt, gulftalent, naukrigulf, dubizzle |
| saudi | bayt, gulftalent, naukrigulf, haraj |
| gcc | bayt, gulftalent, naukrigulf |
| europe | eures |

### Hackathons

| Region | Available Sources |
|--------|-------------------|
| global | devpost, mlh |

### Competitions

| Region | Available Sources |
|--------|-------------------|
| global | kaggle |

### Open Source

| Region | Available Sources |
|--------|-------------------|
| global | github |

### Events

| Region | Available Sources |
|--------|-------------------|
| global | eventbrite |

---

## Error Handling

The API returns standard HTTP status codes:

- `200`: Success
- `400`: Bad request (invalid parameters)
- `404`: Not found
- `500`: Server error

**Error Response Example:**

```json
{
  "detail": "Unknown opportunity type: invalid_type"
}
```

---

## Rate Limiting

- Default: 60 requests per minute per IP
- Configure in `.env` file

---

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Optional API Keys
GITHUB_TOKEN=your_token
KAGGLE_USERNAME=your_username
KAGGLE_API_KEY=your_key
```

---

## Production Deployment

### Using Gunicorn

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Testing

```bash
# Health check
curl http://localhost:8000/api/health

# Get sources
curl "http://localhost:8000/api/sources?opportunity_type=jobs&region=tunisia"

# Scrape jobs
curl -X POST "http://localhost:8000/api/scrape" \
  -H "Content-Type: application/json" \
  -d '{"opportunity_type": "jobs", "region": "tunisia", "max_results": 10}'
```
