"""
Configuration for scrapers - proxy settings and anti-blocking options
"""

# ============================================================================
# PROXY CONFIGURATION (Optional)
# ============================================================================

# Enable/disable proxy usage
USE_PROXIES = False

# Free proxy pool (update regularly from free-proxy-list.net)
# Format: {'http': 'http://ip:port', 'https': 'http://ip:port'}
PROXY_POOL = [
    # Add working proxies here
    # Example:
    # {'http': 'http://103.153.154.178:80', 'https': 'http://103.153.154.178:80'},
    # {'http': 'http://47.74.40.186:8888', 'https': 'http://47.74.40.186:8888'},
]

# ============================================================================
# SCRAPINGBEE CONFIGURATION (Optional - 1000 free requests/month)
# ============================================================================

# Get free API key from: https://app.scrapingbee.com
SCRAPINGBEE_API_KEY = None  # Set to your API key to enable

# ============================================================================
# ANTI-BLOCKING SETTINGS
# ============================================================================

# Request delays (seconds)
MIN_DELAY = 2.0  # Minimum delay between requests
MAX_DELAY = 4.0  # Maximum delay between requests

# Retry settings
MAX_RETRIES = 3  # Number of retry attempts for failed requests
RETRY_BACKOFF = 1  # Backoff factor for exponential retry

# Timeout settings
REQUEST_TIMEOUT = 15  # Request timeout in seconds

# ============================================================================
# SCRAPER-SPECIFIC SETTINGS
# ============================================================================

# Sites that require French headers
FRENCH_SITES = ['tanitjobs', 'emploi_tn', 'aneti']

# Sites with aggressive blocking (may need proxies)
AGGRESSIVE_BLOCKING = ['tanitjobs', 'mlh']

# ============================================================================
# LOGGING
# ============================================================================

# Enable detailed logging
VERBOSE_LOGGING = True

# Log file path (None = console only)
LOG_FILE = None  # Set to 'scraper.log' to enable file logging

# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
1. Basic usage (no proxies):
    from modules import TanitjobsScraper
    scraper = TanitjobsScraper()
    jobs = scraper.scrape(keyword="developer")

2. With proxies:
    # Set USE_PROXIES = True and add proxies to PROXY_POOL above
    scraper = TanitjobsScraper(use_proxies=True)
    jobs = scraper.scrape(keyword="developer")

3. With ScrapingBee:
    # Set SCRAPINGBEE_API_KEY above
    from scrapingbee import ScrapingBeeAPI
    api = ScrapingBeeAPI(api_key=SCRAPINGBEE_API_KEY)
    response = api.get("https://www.tanitjobs.com/offres-emploi?keywords=iot")

4. Update free proxies:
    # Visit: https://free-proxy-list.net/
    # Copy working proxies to PROXY_POOL
    # Test with: python test_scrapers.py
"""

# ============================================================================
# FREE PROXY SOURCES
# ============================================================================

"""
Update proxies regularly from these sources:

1. Free Proxy List: https://free-proxy-list.net/
2. ProxyScrape: https://proxyscrape.com/free-proxy-list
3. GeoNode: https://geonode.com/free-proxy-list
4. ProxyNova: https://www.proxynova.com/proxy-server-list/

Note: Free proxies are unreliable. For production use:
- ScrapingBee (1000 free requests/month)
- Bright Data (has free tier)
- Residential proxies for best results
"""
