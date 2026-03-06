# 🔍 Opportunity Scout

> A modular scraping engine and API to discover jobs, internships, hackathons, competitions, open-source projects, and events — all normalized into a consistent output format.

---

## 🌟 Features

- **🧩 Modular Architecture** — Each source has its own plug-and-play scraper. Add new ones by implementing a simple class and registering it.
- **🌐 Unified API** — A FastAPI backend provides endpoints for discovering sources, scraping data, and applying filters.
- **🧠 Filtering & Ranking** — Built-in tools to filter by skills, experience level, location, and rank results based on user profiles.
- **📦 Standardized Output** — All opportunities follow a uniform schema for easy merging, analysis, and storage.
- **🛡️ Anti-Blocking Measures** — Rotating user agents, randomized delays, exponential backoff, and proxy support for reliable scraping.

---

## 🚀 Quick Start

**1. Install Dependencies**
```bash
pip install -r requirements.txt
```

**2. Run the Server**
```bash
python run_server.py
```

**3. Access the API**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 🧭 Project Structure

```
├── api/                       # FastAPI backend (routes, models, config)
│   ├── routes.py             # API endpoints
│   ├── models.py             # Pydantic models
│   ├── config.py             # Configuration
│   └── scraper_factory.py    # Scraper registration
├── modules/                   # Scrapers, helpers, and aggregator
│   ├── base_scraper.py       # Base scraper class
│   ├── bayt_scraper.py       # Example: Bayt.com scraper
│   └── utils.py              # Filtering, saving, and stats utilities
├── static/                    # Frontend assets (e.g., demo UI)
├── main.py                    # FastAPI app entrypoint
├── run_server.py              # Server launcher script
├── API_USAGE.md               # Detailed API reference
└── requirements.txt           # Python dependencies
```

---

## 🎯 API Quick Reference

For full documentation, see [`API_USAGE.md`](./API_USAGE.md).

### List Available Sources
```bash
curl "http://localhost:8000/api/sources?opportunity_type=jobs&region=tunisia"
```

### Scrape Opportunities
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

### Scrape + Filter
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

---

## 🧪 Python Usage

### Single Scraper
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

bayt = BaytScraper()
gulf = GulfTalentScraper()

all_jobs = []
all_jobs.extend(bayt.scrape(country="tunisia", keyword="informatique"))
all_jobs.extend(gulf.scrape(keyword="developer"))

save_jobs(all_jobs, output_path="jobs_output", format="both")
print(get_stats(all_jobs))
```

### Opportunities Aggregator
```python
from modules import (
    BaytScraper, DevpostScraper, GitHubScraper,
    KaggleScraper, EventbriteScraper, OpportunitiesAggregator
)

aggregator = OpportunitiesAggregator()

aggregator.add_jobs(BaytScraper().scrape(country="tunisia", keyword="developer"))
aggregator.add_hackathons(DevpostScraper().scrape(status="open", keyword="iot"))
aggregator.add_competitions(KaggleScraper().scrape(category="all", status="active"))
aggregator.add_opensource(GitHubScraper().scrape_good_first_issues(language="python"))
aggregator.add_events(EventbriteScraper().scrape(keyword="technology", location="Dubai"))

profile = {
    "skills": ["python", "iot", "embedded"],
    "interests": ["hardware", "automation"],
    "locations": ["Tunisia", "UAE", "Online"],
    "experience_level": "beginner"
}

ranked = aggregator.rank_by_relevance(profile)
entry_level = aggregator.filter_entry_level()

aggregator.save("all_opportunities", format="both")
print(aggregator.get_stats())
```

### Filtering Utilities
```python
from modules.utils import filter_by_skills, filter_by_experience

iot_jobs = filter_by_skills(all_jobs, ["iot", "embedded", "python"])
entry_jobs = filter_by_experience(all_jobs, "Entry Level")
```

---

## 🗂️ Standardized Output Schema

All opportunities are normalized to the following format:

```json
{
  "source": "Bayt_Tunisia",
  "title": "Software Developer",
  "company": "Tech Company",
  "location": "Tunis",
  "country": "Tunisia",
  "experience_level": "Entry Level",
  "skills": "python,iot,embedded",
  "salary_min": "N/A",
  "salary_max": "N/A",
  "job_type": "Full-time",
  "url": "https://...",
  "posted_date": "2026-03-01",
  "description": "...",
  "tags": ["python", "backend"],
  "scraped_at": "2026-03-06T04:42:00"
}
```

Use `modules.utils.save_jobs()` to export to JSON/CSV and `modules.utils.get_stats()` for summaries.

---

## 📌 Supported Sources

### Jobs & Internships

| Site | Regions | Scraper Class |
|------|---------|---------------|
| Bayt.com | Tunisia, Morocco, Algeria, UAE, Saudi, Qatar, Kuwait, Oman, Bahrain | `BaytScraper` |
| GulfTalent.com | GCC | `GulfTalentScraper` |
| NaukriGulf.com | UAE, Saudi | `NaukriGulfScraper` |
| Dubizzle.com | UAE | `DubizzleScraper` |
| Haraj.com.sa | Saudi Arabia | `HarajScraper` |
| Tanitjobs.com | Tunisia | `TanitjobsScraper` |
| Emploi.tn | Tunisia | `EmploiTnScraper` |
| Keejob.com | Tunisia (Internships) | `KeejobScraper` |
| ANETI | Tunisia | `AnetiScraper` |
| EURES | EU (France, Germany, etc.) | `EuresScraper` |

### Hackathons & Competitions

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| Devpost.com | Global | `DevpostScraper` |
| MLH | Global | `MLHScraper` |
| Kaggle | Global | `KaggleScraper` |

### Open-Source Projects

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| GitHub | Global | `GitHubScraper` |

### Events & Conferences

| Site | Coverage | Scraper Class |
|------|----------|---------------|
| Eventbrite | Global | `EventbriteScraper` |

---

## 🛠️ Extending Opportunity Scout

### Adding a New Scraper

1. Create a new file in `modules/` (e.g., `new_scraper.py`).
2. Inherit from `BaseScraper` and implement the `scrape()` method to return normalized records.
3. Register in `api/scraper_factory.py` or extend `OpportunitiesAggregator`.

### Custom Filters

Add or modify functions in `modules/utils.py` and import them in `modules/__init__.py`.

---

## 🧪 Running Tests

```bash
pytest
```

---

## 🛡️ Anti-Blocking Features

| Feature | Details |
|---------|---------|
| Rotating User Agents | Cycles through 6 browser-like agents |
| Headers & Delays | Realistic headers, random 2–4s delays, exponential backoff |
| Proxy Support | Add to `PROXY_POOL` in `base_scraper.py` and enable with `use_proxies=True` |
| Advanced Tools | Integrate ScrapingBee or Cloudscraper for tough sites |

**Troubleshooting 403 Errors:**
- Use residential proxies
- Run during off-peak hours
- Check for site changes

**Example log output:**
```
🔍 Scraping Tanitjobs for 'developer' (3 pages)...
⚠️  403 Forbidden (attempt 1/3), rotating headers...
✅ Tanitjobs page 1: found 15 jobs
✅ Tanitjobs scraping complete: 45 total jobs
```

---

## ✅ Best Practices

- Scrape during off-peak hours (e.g., 2–6 AM local time)
- Cache results to minimize requests
- Stagger scrapes across sites (15–30 min intervals)
- Respect `robots.txt` and terms of service
- Use official APIs where available

---

## ✅ Build With It

- Custom job boards or dashboards
- Alert bots (Slack, Telegram, Discord)
- Personalized opportunity trackers (courses, internships, competitions)
- Research tools (market analysis, talent scouting)
