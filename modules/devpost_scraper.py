"""
Devpost.com scraper for hackathons
"""

import requests
import time
from typing import List, Dict
from datetime import datetime


class DevpostScraper:
    """Scraper for Devpost hackathons using their public API"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.hackathons = []
    
    def scrape(self, status: str = "open", keyword: str = None, max_results: int = 50) -> List[Dict]:
        """
        Scrape Devpost for hackathons
        
        Args:
            status: Hackathon status ('open', 'upcoming', 'ended')
            keyword: Filter by keyword (e.g., 'iot', 'ai', 'web', 'mobile')
            max_results: Maximum number of results
        
        Returns:
            List of standardized hackathon dictionaries
        """
        self.hackathons = []
        
        try:
            # Devpost public API endpoint
            url = "https://devpost.com/api/hackathons"
            params = {
                'status[]': status,
                'per_page': min(max_results, 100)
            }
            
            if keyword:
                params['search'] = keyword
            
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            
            data = resp.json()
            hackathons_data = data.get('hackathons', [])
            
            for h in hackathons_data[:max_results]:
                hackathon = self._parse_hackathon(h)
                if hackathon:
                    self.hackathons.append(hackathon)
            
        except Exception as e:
            print(f"Error scraping Devpost: {e}")
        
        return self.hackathons
    
    def _parse_hackathon(self, data: Dict) -> Dict:
        """Parse hackathon data into standardized format"""
        # Safely extract themes
        themes = data.get('themes', [])
        if isinstance(themes, list):
            # Handle both string and dict themes
            theme_names = []
            for theme in themes:
                if isinstance(theme, str):
                    theme_names.append(theme)
                elif isinstance(theme, dict):
                    theme_names.append(theme.get('name', ''))
            themes_str = ','.join(filter(None, theme_names))
        else:
            themes_str = 'N/A'
        
        return {
            'type': 'hackathon',
            'source': 'Devpost',
            'title': data.get('title', 'N/A'),
            'description': data.get('tagline', 'N/A'),
            'organization': data.get('organization_name', 'N/A'),
            'location': data.get('location', 'Online'),
            'start_date': data.get('submission_period_dates', 'N/A'),
            'end_date': data.get('submission_period_dates', 'N/A'),
            'deadline': data.get('submission_period_dates', 'N/A'),
            'url': data.get('url', 'N/A'),
            'prize': str(data.get('prize_amount', 'N/A')),
            'themes': themes_str if themes_str else 'N/A',
            'status': data.get('open_state', 'N/A'),
            'scraped_at': datetime.now().isoformat()
        }
    
    def get_hackathons(self) -> List[Dict]:
        """Return scraped hackathons"""
        return self.hackathons
    
    def clear_hackathons(self):
        """Clear hackathon list"""
        self.hackathons = []
