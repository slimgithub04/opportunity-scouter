"""
NaukriGulf.com scraper for UAE and Saudi Arabia
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class NaukriGulfScraper(BaseScraper):
    """Scraper for NaukriGulf.com job listings"""
    
    def scrape(self, keyword: str = "software", location: str = "uae", max_pages: int = 2) -> List[Dict]:
        """
        Scrape NaukriGulf.com for jobs
        
        Args:
            keyword: Search keyword (software, developer, engineer, etc.)
            location: Location filter (uae, saudi, gulf, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = f"https://www.naukrigulf.com/{keyword}-jobs-in-{location}"
        
        for page in range(1, max_pages + 1):
            url = f"{base_url}?page={page}" if page > 1 else base_url
            
            try:
                resp = self.session.get(url, timeout=10)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup)
                self.jobs.extend(jobs)
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # NaukriGulf specific selectors
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|tuple|card|listing'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|job'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company
        company_elem = card.find(['span', 'div'], class_=re.compile(r'company|employer'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|city'))
        if location_elem:
            location_text = location_elem.get_text(strip=True)[:50]
            job['location'] = location_text
            job['country'] = self._detect_country(location_text)
        
        # Experience
        exp_elem = card.find(string=re.compile(r'\d+\s*-\s*\d+\s*year', re.I))
        if exp_elem:
            job['experience_level'] = self._detect_experience(exp_elem)
        else:
            job['experience_level'] = self._detect_experience(job['title'])
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.naukrigulf.com{href}"
        
        # Job type
        job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'NaukriGulf')
    
    def _detect_country(self, location: str) -> str:
        """Detect country from location string"""
        location_lower = location.lower()
        
        gcc_map = {
            'dubai': 'UAE', 'abu dhabi': 'UAE', 'sharjah': 'UAE', 'uae': 'UAE',
            'riyadh': 'Saudi Arabia', 'jeddah': 'Saudi Arabia', 'saudi': 'Saudi Arabia',
            'doha': 'Qatar', 'qatar': 'Qatar',
            'kuwait': 'Kuwait', 'manama': 'Bahrain', 'muscat': 'Oman'
        }
        
        for key, country in gcc_map.items():
            if key in location_lower:
                return country
        
        return 'GCC'
