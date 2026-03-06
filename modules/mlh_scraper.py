"""
MLH (Major League Hacking) scraper for hackathons
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import re
import time
import random
from typing import List, Dict, Optional
from datetime import datetime


class MLHScraper:
    """Scraper for Major League Hacking events with anti-blocking"""
    
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ]
    
    def __init__(self):
        self.session = requests.Session()
        self._setup_retries()
        self._update_headers()
        self.hackathons = []
    
    def _setup_retries(self):
        """Setup exponential backoff retry strategy"""
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[403, 429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def _update_headers(self):
        """Update session headers with realistic browser headers"""
        self.session.headers.update({
            'User-Agent': random.choice(self.USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0'
        })
    
    def _safe_request(self, url: str) -> Optional[requests.Response]:
        """Make safe request with retries"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Human-like delay
                time.sleep(random.uniform(2.0, 4.0))
                
                # Rotate headers
                self._update_headers()
                
                response = self.session.get(url, timeout=15)
                
                if response.status_code == 200:
                    return response
                elif response.status_code == 403:
                    if attempt < max_retries - 1:
                        print(f"⚠️ MLH 403 (attempt {attempt + 1}/{max_retries})")
                        continue
                    return None
                else:
                    return None
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    continue
                print(f"❌ MLH request error: {e}")
                return None
        
        return None
    
    def scrape(self, season: str = "current", region: str = None) -> List[Dict]:
        """
        Scrape MLH for hackathons with multiple URL fallbacks
        
        Args:
            season: Season filter ('current', 'upcoming', 'past')
            region: Region filter (e.g., 'NA', 'EU', 'APAC', 'MEA')
        
        Returns:
            List of standardized hackathon dictionaries
        """
        self.hackathons = []
        
        print(f"🔍 Scraping MLH hackathons...")
        
        # Try multiple URLs in order of preference
        urls_to_try = [
            "https://mlh.io/seasons/2026/events",
            "https://mlh.io/seasons/2025/events", 
            f"https://mlh.io/seasons/{season}/events",
            "https://mlh.io/events",
            "https://mlh.io"
        ]
        
        for url in urls_to_try:
            try:
                resp = self._safe_request(url)
                
                if not resp:
                    print(f"⚠️ MLH URL failed: {url}")
                    continue
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                
                # Try multiple selectors
                events = soup.find_all(['div', 'article'], class_=re.compile(r'event|hackathon'))
                
                if not events:
                    # Try alternative selectors
                    events = soup.find_all(['div', 'article'], attrs={'data-event': True})
                
                if not events:
                    events = soup.find_all('a', href=re.compile(r'/events/'))
                
                if events:
                    print(f"✅ MLH found {len(events)} events at {url}")
                    for event in events:
                        hackathon = self._parse_event(event)
                        if hackathon:
                            if region and region.upper() not in hackathon.get('location', '').upper():
                                continue
                            self.hackathons.append(hackathon)
                    break
                else:
                    print(f"⚠️ No events found at {url}")
                
            except Exception as e:
                print(f"❌ Error scraping MLH from {url}: {e}")
                continue
        
        if not self.hackathons:
            print("⚠️ MLH scraping returned no results (site may be blocking or structure changed)")
        else:
            print(f"✅ MLH scraping complete: {len(self.hackathons)} hackathons")
        
        return self.hackathons
    
    def _parse_event(self, event) -> Dict:
        """Parse event card into standardized format"""
        hackathon = {
            'type': 'hackathon',
            'source': 'MLH',
            'title': 'N/A',
            'description': 'N/A',
            'organization': 'MLH',
            'location': 'N/A',
            'start_date': 'N/A',
            'end_date': 'N/A',
            'deadline': 'N/A',
            'url': 'N/A',
            'prize': 'N/A',
            'themes': 'N/A',
            'status': 'open',
            'scraped_at': datetime.now().isoformat()
        }
        
        # Title
        title_elem = event.find(['h2', 'h3', 'a'])
        if title_elem:
            hackathon['title'] = title_elem.get_text(strip=True)
        
        # Location
        location_elem = event.find(['span', 'div'], class_=re.compile(r'location'))
        if location_elem:
            hackathon['location'] = location_elem.get_text(strip=True)
        
        # Date
        date_elem = event.find(['span', 'div', 'time'], class_=re.compile(r'date'))
        if date_elem:
            hackathon['start_date'] = date_elem.get_text(strip=True)
        
        # URL
        link_elem = event.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                hackathon['url'] = href
            else:
                hackathon['url'] = f"https://mlh.io{href}"
        
        return hackathon if hackathon['title'] != 'N/A' else None
    
    def get_hackathons(self) -> List[Dict]:
        """Return scraped hackathons"""
        return self.hackathons
