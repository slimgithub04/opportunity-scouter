"""
Bayt.com scraper for Maghreb and GCC regions
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class BaytScraper(BaseScraper):
    """Scraper for Bayt.com job listings"""
    
    COUNTRY_MAP = {
        # Maghreb
        'tunisia': 'Tunisia',
        'morocco': 'Morocco',
        'algeria': 'Algeria',
        # GCC
        'uae': 'United Arab Emirates',
        'saudi-arabia': 'Saudi Arabia',
        'qatar': 'Qatar',
        'kuwait': 'Kuwait',
        'oman': 'Oman',
        'bahrain': 'Bahrain'
    }
    
    CITY_TO_COUNTRY = {
        # Maghreb cities
        'tunis': 'Tunisia', 'ariana': 'Tunisia', 'sfax': 'Tunisia',
        'casablanca': 'Morocco', 'rabat': 'Morocco', 'marrakech': 'Morocco',
        'alger': 'Algeria', 'oran': 'Algeria', 'constantine': 'Algeria',
        # GCC cities
        'dubai': 'UAE', 'abu dhabi': 'UAE', 'sharjah': 'UAE',
        'riyadh': 'Saudi Arabia', 'jeddah': 'Saudi Arabia', 'dammam': 'Saudi Arabia',
        'doha': 'Qatar', 'manama': 'Bahrain',
        'muscat': 'Oman', 'kuwait city': 'Kuwait'
    }
    
    def scrape(self, country: str = "tunisia", keyword: str = "developer", max_pages: int = 1) -> List[Dict]:
        """
        Scrape Bayt.com for a specific country and keyword
        
        Args:
            country: Country code (tunisia, morocco, uae, saudi-arabia, etc.)
            keyword: Search keyword (developer, informatique, engineer, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        
        for page in range(1, max_pages + 1):
            url = self._build_url(country, keyword, page)
            
            try:
                resp = self.session.get(url, timeout=10)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup, country)
                self.jobs.extend(jobs)
                
                time.sleep(2)  # Polite scraping
                
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue
        
        return self.jobs
    
    def _build_url(self, country: str, keyword: str, page: int) -> str:
        """Build Bayt URL for given parameters"""
        base_url = f"https://www.bayt.com/en/{country}/jobs/{keyword}-jobs/"
        if page > 1:
            return f"{base_url}?page={page}"
        return base_url
    
    def _parse_page(self, soup: BeautifulSoup, country: str) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Multiple selector strategies for robustness
        containers = soup.find_all(['article', 'div'], class_=re.compile(r'job|card|result|listing'))
        
        for container in containers:
            job = self._parse_job_card(container, country)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, container, country: str) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = container.find(['h2', 'h3', 'a'], class_=re.compile(r'title|job-title'))
        if not title_elem:
            title_elem = container.find(['h2', 'h3', 'a'])
        
        if title_elem:
            job['title'] = title_elem.get_text(strip=True)[:100]
        else:
            return None
        
        # Company
        company_elem = container.find(string=re.compile(r'company|entreprise', re.I))
        if company_elem:
            job['company'] = re.sub(r'[\W_]+', ' ', company_elem.strip())[:50]
        
        # Location
        location_elem = container.find(string=re.compile(r'tunis|casablanca|alger|dubai|riyadh|doha', re.I))
        if location_elem:
            location_text = location_elem.strip()[:50]
            job['location'] = location_text
            # Try to infer country from city
            for city, country_name in self.CITY_TO_COUNTRY.items():
                if city in location_text.lower():
                    job['country'] = country_name
                    break
        
        # Fallback country from URL parameter
        if job['country'] == 'N/A':
            job['country'] = self.COUNTRY_MAP.get(country, country.title())
        
        # URL
        link_elem = container.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.bayt.com{href}"
        
        # Experience level from title
        job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type from title
        job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills extraction
        job['skills'] = self._extract_skills(job['title'])
        
        # Metadata
        job['source'] = f"Bayt_{country.title()}"
        job['scraped_at'] = self.session.headers.get('scraped_at', 'N/A')
        
        return self._add_metadata(job, f"Bayt_{country.title()}")
