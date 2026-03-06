# Anti-Blocking Guide for Opportunity Scout Scrapers

## Overview

This guide explains how to handle 403 Forbidden errors and bot detection when scraping job sites and opportunity platforms.

## Built-in Anti-Blocking Features ✅

All scrapers automatically include:

1. **Rotating User-Agents** - 6 different browser signatures
2. **Realistic Headers** - Complete browser header sets (Sec-Fetch-*, DNT, Accept-Language)
3. **Exponential Backoff** - Automatic retry with increasing delays
4. **Smart Delays** - Random 2-4 second delays between requests
5. **Session Management** - Persistent connections with pooling
6. **French Site Support** - Special headers for Tanitjobs, Emploi.tn

## Quick Fixes for 403 Errors

### Option 1: Use ScrapingBee (Recommended - Easiest)

**Free tier: 1000 requests/month**

1. Sign up at https://app.scrapingbee.com (free account)
2. Get your API key
3. Install package:
```bash
pip install scrapingbee
```

4. Use it:
```python
from scrapingbee import ScrapingBeeAPI

api = ScrapingBeeAPI(api_key="YOUR_FREE_KEY")
response = api.get("https://www.tanitjobs.com/offres-emploi?keywords=iot")

from bs4 import BeautifulSoup
soup = BeautifulSoup(response.content, 'html.parser')
# Parse as normal
```

**Pros**: Works instantly, handles all blocking, 1000 free requests
**Cons**: Limited free tier, requires API key

### Option 2: Add Free Proxies

1. Get free proxies from:
   - https://free-proxy-list.net/
   - https://proxyscrape.com/free-proxy-list
   - https://geonode.com/free-proxy-list

2. Add to `scraper_config.py`:
```python
PROXY_POOL = [
    {'http': 'http://103.153.154.178:80', 'https': 'http://103.153.154.178:80'},
    {'http': 'http://47.74.40.186:8888', 'https': 'http://47.74.40.186:8888'},
]
USE_PROXIES = True
```

3. Use with scrapers:
```python
from modules import TanitjobsScraper

scraper = TanitjobsScraper(use_proxies=True)
jobs = scraper.scrape(keyword="developer")
```

**Pros**: Free, no API key needed
**Cons**: Unreliable, need to update regularly, slower

### Option 3: Use Cloudscraper (Cloudflare Bypass)

For sites using Cloudflare protection:

```bash
pip install cloudscraper
```

```python
import cloudscraper

scraper = cloudscraper.create_scraper()
response = scraper.get("https://www.tanitjobs.com/offres-emploi?keywords=iot")
```

**Pros**: Bypasses Cloudflare, free
**Cons**: Only works for Cloudflare sites

### Option 4: Reduce Scraping Frequency

Modify delays in `modules/base_scraper.py`:

```python
# Increase delays
time.sleep(random.uniform(5.0, 8.0))  # Instead of 2-4 seconds
```

**Pros**: Free, simple
**Cons**: Much slower scraping

## Testing Your Setup

Run the test script:

```bash
python test_scrapers.py
```

This tests:
- ✅ Devpost (usually works)
- ⚠️ MLH (sometimes blocks)
- ⚠️ Tanitjobs (aggressive blocking)

## Production Deployment Strategy

### 1. Staggered Scraping Schedule

Don't scrape all sites at once. Use cron jobs:

```bash
# Scrape different sites at different times
0 2 * * * python scraper.py --site=tanitjobs >> logs/tanit.log
15 2 * * * python scraper.py --site=keejob >> logs/keejob.log
30 2 * * * python scraper.py --site=bayt >> logs/bayt.log
45 2 * * * python scraper.py --site=devpost >> logs/devpost.log
```

### 2. Cache Results

Don't scrape every time. Cache for 6-24 hours:

```python
import json
from datetime import datetime, timedelta

def get_cached_or_scrape(cache_file, max_age_hours=12):
    try:
        with open(cache_file, 'r') as f:
            data = json.load(f)
            cached_time = datetime.fromisoformat(data['cached_at'])
            if datetime.now() - cached_time < timedelta(hours=max_age_hours):
                return data['results']
    except:
        pass
    
    # Cache expired or doesn't exist - scrape
    results = scraper.scrape()
    with open(cache_file, 'w') as f:
        json.dump({
            'cached_at': datetime.now().isoformat(),
            'results': results
        }, f)
    return results
```

### 3. Fallback Strategy

If one source fails, continue with others:

```python
sources = ['bayt', 'tanitjobs', 'emploi_tn', 'keejob']
all_jobs = []

for source in sources:
    try:
        scraper = get_scraper(source)
        jobs = scraper.scrape(keyword="developer")
        all_jobs.extend(jobs)
        print(f"✅ {source}: {len(jobs)} jobs")
    except Exception as e:
        print(f"⚠️ {source} failed: {e}")
        continue  # Move to next source

print(f"Total: {len(all_jobs)} jobs from {len(sources)} sources")
```

## Monitoring & Logging

The scrapers provide detailed feedback:

```
🔍 Scraping Tanitjobs for 'developer' (3 pages)...
⚠️ 403 Forbidden (attempt 1/3), rotating headers...
✅ Tanitjobs page 1: found 15 jobs
⚠️ Tanitjobs page 2: no jobs found
✅ Tanitjobs page 3: found 12 jobs
✅ Tanitjobs scraping complete: 27 total jobs
```

## Troubleshooting

### Still getting 403 errors?

1. **Check your IP**: Some sites block datacenter IPs (AWS, DigitalOcean, etc.)
   - Solution: Use residential proxies or ScrapingBee

2. **Too frequent requests**: You're scraping too fast
   - Solution: Increase delays, reduce max_pages

3. **Site structure changed**: Selectors may be outdated
   - Solution: Check site HTML, update selectors

4. **Cloudflare protection**: Site uses advanced bot detection
   - Solution: Use cloudscraper or ScrapingBee

5. **IP banned**: Your IP is temporarily blocked
   - Solution: Wait 24 hours, use proxy, or use ScrapingBee

### Kaggle returning 400 Bad Request?

Kaggle's API requires authentication. You have two options:

**Option 1: Use Kaggle API (Recommended)**

1. Get your Kaggle API credentials:
   - Go to https://www.kaggle.com/settings
   - Click "Create New API Token"
   - Download kaggle.json

2. Add credentials to `.env`:
```bash
KAGGLE_USERNAME=your_username
KAGGLE_API_KEY=your_api_key
```

3. The scraper will automatically use API access

**Option 2: Web Scraping (Fallback)**

If no credentials are provided, the scraper automatically falls back to web scraping the Kaggle website. This works without authentication but may return fewer results.

### MLH returning no results?

MLH frequently changes their URL structure. The scraper tries multiple URLs:
- https://mlh.io/seasons/2026/events
- https://mlh.io/seasons/2025/events
- https://mlh.io/events
- https://mlh.io

If none work, check their site manually and update URLs in `modules/mlh_scraper.py`.

### Tanitjobs always fails?

Tanitjobs has aggressive bot detection. Best solutions:
1. Use ScrapingBee (recommended)
2. Use residential proxies
3. Scrape during off-peak hours (2-6 AM Tunisia time)
4. Reduce frequency (once per day max)

## Best Practices

✅ **DO:**
- Scrape during off-peak hours (2-6 AM local time)
- Cache results for 6-24 hours
- Use ScrapingBee for problematic sites
- Respect robots.txt
- Add delays between requests
- Handle errors gracefully

❌ **DON'T:**
- Scrape the same site multiple times per hour
- Use datacenter IPs without proxies
- Ignore 403 errors (they can lead to IP bans)
- Scrape without delays
- Hammer sites with parallel requests

## Cost Comparison

| Solution | Cost | Reliability | Setup Time |
|----------|------|-------------|------------|
| Built-in (current) | Free | Medium | 0 min |
| ScrapingBee | Free (1000/mo) | High | 5 min |
| Free Proxies | Free | Low | 15 min |
| Cloudscraper | Free | Medium | 5 min |
| Residential Proxies | $50-200/mo | Very High | 30 min |

**Recommendation**: Start with built-in, add ScrapingBee for blocked sites.

## Support

If you continue to have issues:

1. Run `python test_scrapers.py` and share output
2. Check logs for specific error messages
3. Try ScrapingBee free tier
4. Consider using official APIs when available (GitHub, Kaggle have APIs)

## Updates

This system is designed to be resilient, but sites change. If scrapers break:

1. Check if site structure changed (inspect HTML)
2. Update selectors in scraper files
3. Try alternative URLs
4. Consider switching to official APIs

---

**Remember**: The goal is reliable data collection for Opportunity Scout. It's better to have fewer sources working reliably than many sources failing frequently.
