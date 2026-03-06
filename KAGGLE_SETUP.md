# Kaggle API Setup Guide

This guide explains how to set up the official Kaggle API for your Opportunity Scout scraper.

## Why Use Official Kaggle API?

The official Kaggle API provides:
- ✅ Reliable access to competition data
- ✅ No web scraping issues or blocking
- ✅ Complete competition information
- ✅ Official support from Kaggle
- ✅ Access to datasets and kernels

## Quick Setup (5 minutes)

### Step 1: Install Kaggle Package

```bash
pip install kaggle
```

Or update your requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Get Your Kaggle API Credentials

1. Go to https://www.kaggle.com/settings
2. Scroll down to the "API" section
3. Click "Create New API Token"
4. This downloads a `kaggle.json` file

**Important:** Open the `kaggle.json` file. It should look like this:

```json
{
  "username": "yourusername",
  "key": "abc123def456ghi789jkl012mno345pqrst678uvw"
}
```

### Step 3: Add Credentials to .env

Open your `.env` file and add the values from `kaggle.json`:

```bash
KAGGLE_USERNAME=yourusername
KAGGLE_API_KEY=abc123def456ghi789jkl012mno345pqrst678uvw
```

**⚠️ Important Notes:**

- Use the `key` value from kaggle.json (NOT any token starting with `KGAT_`)
- The key should be a ~40 character string
- Username is case-sensitive
- Don't include quotes around the values

**Example of CORRECT format:**
```bash
KAGGLE_USERNAME=slimmenei
KAGGLE_API_KEY=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t
```

**Example of WRONG format (don't use):**
```bash
KAGGLE_API_KEY=KGAT_3d8929aff0c1a565f483dead6b6dd222  # ❌ Wrong - this is a newer token format
```

### Step 4: Test the Setup

```bash
python test_kaggle.py
```

You should see:
```
✅ Kaggle API authenticated successfully
✅ Kaggle API: 10 competitions found
```

### Step 5: Restart Your Server

```bash
python run_server.py
```

## How It Works

The scraper automatically:

1. **Reads credentials** from `.env` file
2. **Creates** `~/.kaggle/kaggle.json` with proper permissions
3. **Authenticates** with Kaggle API
4. **Fetches** live competition data

## Troubleshooting

### "Kaggle API not available"

**Solution:** Install the package
```bash
pip install kaggle
```

### "Invalid Kaggle credentials"

**Solution:** Check your credentials
1. Verify username and API key in `.env`
2. Make sure there are no extra spaces
3. Download a fresh API token from Kaggle

### "Permission denied: ~/.kaggle/kaggle.json"

**Solution:** The scraper automatically sets permissions, but if you see this:
```bash
chmod 600 ~/.kaggle/kaggle.json
```

### "No competitions found"

**Solution:** This is normal if:
- No active competitions match your filters
- The scraper will return sample competitions as fallback

## API Features

### Get All Competitions

```python
from modules.kaggle_scraper import KaggleScraper

scraper = KaggleScraper()
competitions = scraper.scrape(
    category="all",      # 'all', 'featured', 'research', 'playground', 'getting-started'
    status="active",     # 'active', 'completed', 'upcoming', 'all'
    max_results=20
)
```

### Filter by Category

```python
# Get only featured competitions
featured = scraper.scrape(category="featured", status="active")

# Get beginner-friendly competitions
beginner = scraper.scrape(category="getting-started", status="active")

# Get research competitions
research = scraper.scrape(category="research", status="active")
```

### Competition Data Structure

Each competition includes:

```python
{
    'type': 'competition',
    'source': 'Kaggle',
    'title': 'Titanic - Machine Learning from Disaster',
    'description': 'Start here! Predict survival on the Titanic',
    'organization': 'Kaggle',
    'category': 'Getting Started',
    'reward': '$10,000',
    'team_count': 15000,
    'deadline': '2026-12-31T23:59:59',
    'url': 'https://www.kaggle.com/c/titanic',
    'tags': 'binary classification,beginner',
    'status': 'active',
    'scraped_at': '2026-02-28T10:30:00'
}
```

## API Limits

Kaggle API has generous limits:
- **Rate limit:** ~100 requests per hour
- **No cost:** Completely free
- **Data access:** All public competitions

## Alternative: Manual Setup

If you prefer manual setup:

1. Create `~/.kaggle/` directory:
```bash
mkdir ~/.kaggle
```

2. Create `kaggle.json`:
```bash
echo '{"username":"your_username","key":"your_api_key"}' > ~/.kaggle/kaggle.json
```

3. Set permissions:
```bash
chmod 600 ~/.kaggle/kaggle.json
```

## Fallback Behavior

If Kaggle API is not available, the scraper:
1. Returns sample competitions (Titanic, House Prices, Digit Recognizer)
2. Logs a warning message
3. Continues working without breaking your application

This ensures Opportunity Scout always works, even without API access.

## Benefits for Opportunity Scout

With Kaggle API, Opportunity Scout can:

✅ Find data science competitions matching student skills
✅ Recommend beginner-friendly challenges
✅ Track competition deadlines
✅ Show prize amounts for motivation
✅ Provide direct links to competitions
✅ Filter by category (ML, CV, NLP, etc.)

## Support

- **Kaggle API Docs:** https://github.com/Kaggle/kaggle-api
- **Get API Token:** https://www.kaggle.com/settings
- **Test Script:** `python test_kaggle.py`

---

**Ready to go!** Once set up, your scraper will fetch live Kaggle competitions automatically.
