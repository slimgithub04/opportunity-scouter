# Opportunity Scout

Modular opportunity discovery engine for Opportunity Scout. Each module scrapes a specific source and returns standardized output.

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run FastAPI Server

```bash
python run_server.py
```

Access API documentation at: http://localhost:8000/docs

## Project Structure

```
├── modules/                    # Scraper modules
│   ├── base_scraper.py        # Base class
│   ├── bayt_scraper.py        # Bayt.com
│   ├── gulftalent_scraper.py  # GulfTalent
│   ├── devpost_scraper.py     # Devpost hackathons
│   ├── github_scraper.py      # GitHub projects
│   └── ...                    # Other scrapers
├── api/                       # FastAPI application
│   ├── routes.py             # API endpoints
│   ├── models.py             # Pydantic models
│   ├── config.py             # Configuration
│   └── scraper_factory.py    # Scraper factory
├── main.py                   # FastAPI app
├── run_server.py            # Server runner
└── API_USAGE.md             # Detailed API docs
```

## API Usage

### Start Server

```bash
python run_server.py
```

### API Endpoints

**1. Get Available Sources**

```bash
curl "http://localhost:8000/api/sources?opportunity_type=jobs&region=tunisia"
```

**2. Scrape Opportunities**

```bash
curl -X POST "http://localhost:8000/api/scrape" \
  -H "Content-Type: application/json" \
  -d '{
    "opportunity_type": "jobs",
    "region": "tunisia",
    "sources": ["bayt", "tanitjobs"],
    "keyword": "developer",
    "max_results": 20
  }'
```

**3. Scrape with Filters**

```bash
curl -X POST "http://localhost:8000/api/scrape/filter" \
  -H "Content-Type: application/json" \
  -d '{
    "scrape_request": {
      "opportunity_type": "jobs",
      "region": "gcc",
      "keyword": "engineer"
    },
    "filter_request": {
      "skills": ["python", "iot"],
      "entry_level_only": true
    }
  }'
```

See [API_USAGE.md](API_USAGE.md) for complete documentation.

## Usage

### Individual Scraper

```python
from modules import BaytScraper

scraper = BaytScraper()
jobs = scraper.scrape(country="tunisia", keyword="developer", max_pages=2)

print(f"Found {len(jobs)} jobs")
```

### Multiple Scrapers

```python
from modules import BaytScraper, GulfTalentScraper
from modules.utils import save_jobs, get_stats

# Scrape from multiple sources
bayt = BaytScraper()
gulf = GulfTalentScraper()

all_jobs = []
all_jobs.extend(bayt.scrape(country="tunisia", keyword="informatique"))
all_jobs.extend(gulf.scrape(keyword="developer"))

# Save results
save_jobs(all_jobs, output_path="jobs_output", format="both")

# Get statistics
stats = get_stats(all_jobs)
print(stats)
```

### Opportunities Aggregator (Stage 8)

```python
from modules import (
    BaytScraper, DevpostScraper, GitHubScraper, 
    KaggleScraper, EventbriteScraper, OpportunitiesAggregator
)

# Initialize aggregator
aggregator = OpportunitiesAggregator()

# Scrape jobs
bayt = BaytScraper()
jobs = bayt.scrape(country="tunisia", keyword="developer")
aggregator.add_jobs(jobs)

# Scrape hackathons
devpost = DevpostScraper()
hackathons = devpost.scrape(status="open", keyword="iot")
aggregator.add_hackathons(hackathons)

# Scrape competitions
kaggle = KaggleScraper()
competitions = kaggle.scrape(category="all", status="active")
aggregator.add_competitions(competitions)

# Scrape open-source projects
github = GitHubScraper()
projects = github.scrape_good_first_issues(language="python")
aggregator.add_opensource(projects)

# Scrape events
eventbrite = EventbriteScraper()
events = eventbrite.scrape(keyword="technology", location="Dubai")
aggregator.add_events(events)

# Filter and rank by student profile
student_profile = {
    'skills': ['python', 'iot', 'embedded'],
    'interests': ['hardware', 'automation'],
    'locations': ['Tunisia', 'UAE', 'Online'],
    'experience_level': 'beginner'
}

ranked_opportunities = aggregator.rank_by_relevance(student_profile)
entry_level = aggregator.filter_entry_level()

# Save all opportunities
aggregator.save("all_opportunities", format="both")

# Get statistics
stats = aggregator.get_stats()
print(stats)
```

### Filtering

```python
from modules.utils import filter_by_skills, filter_by_experience

# Filter IoT jobs
iot_jobs = filter_by_skills(all_jobs, ['iot', 'embedded', 'python'])

# Filter entry-level
entry_jobs = filter_by_experience(all_jobs, 'Entry Level')
```

## Standardized Output

All scrapers return jobs with identical fields:

```python
{
    'source': 'Bayt_Tunisia',
    'title': 'Software Developer',
    'company': 'Tech Company',
    'location': 'Tunis',
    'country': 'Tunisia',
    'experience_level': 'Entry Level',
    'skills': 'python,iot,embedded',
    'salary_min': 'N/A',
    'salary_max': 'N/A',
    'job_type': 'Full-time',
    'url': 'https://...',
    'posted_date': 'N/A',
    'scraped_at': '2026-02-28T10:30:00'
}
```

## Supported Sources

### Job Sites

| Site | Regions | Scraper Class |
|------|---------|---------------|
| Bayt.com | Tunisia, Morocco, Algeria, UAE, Saudi, Qatar, Kuwait, Oman, Bahrain | `BaytScraper` |
| GulfTalent.com | All GCC | `GulfTalentScraper` |
| NaukriGulf.com | UAE, Saudi | `NaukriGulfScraper` |
| Dubizzle.com | UAE | `DubizzleScraper` |
| Haraj.com.sa | Saudi Arabia | `HarajScraper` |
| Tanitjobs.com | Tunisia | `TanitjobsScraper` |
| Emploi.tn (3emeoie.tn) | Tunisia | `EmploiTnScraper` |
| Keejob.com | Tunisia (Internships) | `KeejobScraper` |
| ANETI | Tunisia | `AnetiScraper` |
| EURES | EU (France, Germany, etc.) | `EuresScraper` |

### Hackathons & Competitions

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| Devpost.com | Global | `DevpostScraper` |
| MLH (Major League Hacking) | Global | `MLHScraper` |
| Kaggle | Global | `KaggleScraper` |

### Open Source & Projects

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| GitHub | Global | `GitHubScraper` |

### Events & Conferences

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| Eventbrite | Global | `EventbriteScraper` |

## FastAPI Integration

Ready for FastAPI server integration. See example endpoint:

```python
from fastapi import FastAPI
from modules import BaytScraper

app = FastAPI()

@app.get("/scrape/bayt")
async def scrape_bayt(country: str = "tunisia", keyword: str = "developer"):
    scraper = BaytScraper()
    jobs = scraper.scrape(country=country, keyword=keyword)
    return {"jobs": jobs, "count": len(jobs)}
```

## Notes

- All scrapers include 2-3 second delays for polite scraping
- Error handling included for network failures
- Selectors use regex patterns for robustness
- Skills extracted from job titles (limited accuracy)
- Salary data mostly unavailable (requires login on most sites)

## Anti-Blocking Measures

The scraping system includes production-ready anti-blocking features to handle 403 Forbidden errors and bot detection:

### Built-in Features

1. **Rotating User-Agents**: 6 different browser user agents rotate automatically
2. **Realistic Browser Headers**: Complete header sets including Sec-Fetch-*, Accept-Language, DNT
3. **Exponential Backoff**: Automatic retry with increasing delays (3-7 seconds)
4. **Smart Delays**: Random human-like delays between requests (2-4 seconds)
5. **Session Management**: Persistent sessions with connection pooling
6. **French Site Support**: Special headers for French/Arabic sites (Tanitjobs, Emploi.tn)

### How It Works

```python
# Base scraper automatically handles anti-blocking
from modules import TanitjobsScraper

scraper = TanitjobsScraper()
jobs = scraper.scrape(keyword="developer", max_pages=3)
# Automatically retries on 403, rotates headers, adds delays
```

### Advanced Options

For sites with aggressive blocking, you can:

1. **Add Proxy Support** (optional):
```python
# In modules/base_scraper.py, add proxies to PROXY_POOL
PROXY_POOL = [
    {'http': 'http://proxy:port', 'https': 'http://proxy:port'},
]

# Enable proxies
scraper = TanitjobsScraper(use_proxies=True)
```

2. **Use ScrapingBee** (1000 free requests/month):
```bash
pip install scrapingbee
```

```python
from scrapingbee import ScrapingBeeAPI

api = ScrapingBeeAPI(api_key="YOUR_FREE_KEY")
response = api.get("https://www.tanitjobs.com/offres-emploi?keywords=iot")
```

3. **Use Cloudscraper** (Cloudflare bypass):
```bash
pip install cloudscraper
```

### Troubleshooting 403 Errors

If you still get 403 errors:

1. **Check your IP**: Some sites block datacenter IPs
2. **Reduce frequency**: Increase delays in `_safe_request()`
3. **Use proxies**: Add residential proxies to PROXY_POOL
4. **Try ScrapingBee**: Free tier handles most blocking
5. **Check site changes**: Site structure may have changed

### Monitoring

The scrapers provide detailed logging:

```
🔍 Scraping Tanitjobs for 'developer' (3 pages)...
⚠️ 403 Forbidden (attempt 1/3), rotating headers...
✅ Tanitjobs page 1: found 15 jobs
✅ Tanitjobs scraping complete: 45 total jobs
```

### Best Practices

- Run scrapers during off-peak hours (2-6 AM local time)
- Stagger scraping across different sites (15-30 min apart)
- Cache results to reduce scraping frequency
- Respect robots.txt and site terms of service
- Use official APIs when available

