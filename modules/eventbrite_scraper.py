"""
Eventbrite scraper for tech conferences and events
"""

import requests
from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from datetime import datetime


class EventbriteScraper:
    """Scraper for Eventbrite tech events and conferences"""
    
    def __init__(self, api_token: str = None):
        """
        Initialize Eventbrite scraper
        
        Args:
            api_token: Eventbrite API token (optional, for authenticated requests)
        """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        if api_token:
            self.session.headers['Authorization'] = f'Bearer {api_token}'
        
        self.events = []
    
    def scrape(self, keyword: str = "technology", location: str = None, max_results: int = 30) -> List[Dict]:
        """
        Scrape Eventbrite for events
        
        Args:
            keyword: Search keyword (technology, ai, iot, developer, etc.)
            location: Location filter (e.g., 'Dubai', 'Tunis', 'Online')
            max_results: Maximum number of results
        
        Returns:
            List of standardized event dictionaries
        """
        self.events = []
        
        try:
            # Eventbrite search URL
            url = "https://www.eventbrite.com/d/online/technology"
            
            params = {
                'q': keyword,
                'page': 1
            }
            
            if location:
                params['location'] = location
            
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            event_cards = soup.find_all(['div', 'article'], class_=re.compile(r'event|card|search-result'))
            
            for card in event_cards[:max_results]:
                event = self._parse_event(card)
                if event:
                    self.events.append(event)
            
            time.sleep(2)
        
        except Exception as e:
            print(f"Error scraping Eventbrite: {e}")
        
        return self.events
    
    def _parse_event(self, card) -> Dict:
        """Parse event card into standardized format"""
        event = {
            'type': 'conference',
            'source': 'Eventbrite',
            'title': 'N/A',
            'description': 'N/A',
            'organization': 'N/A',
            'location': 'N/A',
            'start_date': 'N/A',
            'end_date': 'N/A',
            'price': 'N/A',
            'url': 'N/A',
            'category': 'N/A',
            'scraped_at': datetime.now().isoformat()
        }
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|name'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'a'])
        
        if title_elem:
            event['title'] = title_elem.get_text(strip=True)
        else:
            return None
        
        # Organization
        org_elem = card.find(['span', 'div'], class_=re.compile(r'organizer|host'))
        if org_elem:
            event['organization'] = org_elem.get_text(strip=True)
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|venue'))
        if location_elem:
            event['location'] = location_elem.get_text(strip=True)
        
        # Date
        date_elem = card.find(['time', 'span'], class_=re.compile(r'date|time'))
        if date_elem:
            event['start_date'] = date_elem.get_text(strip=True)
        
        # Price
        price_elem = card.find(['span', 'div'], class_=re.compile(r'price|cost'))
        if price_elem:
            event['price'] = price_elem.get_text(strip=True)
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                event['url'] = href
            else:
                event['url'] = f"https://www.eventbrite.com{href}"
        
        return event
    
    def get_events(self) -> List[Dict]:
        """Return scraped events"""
        return self.events
