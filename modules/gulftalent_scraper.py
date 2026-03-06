"""
GulfTalent.com scraper for GCC region
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class GulfTalentScraper(BaseScraper):
    """Scraper for GulfTalent.com job listings"""
    
    GCC_CITIES = {
        'dubai': 'UAE', 'abu dhabi': 'UAE', 'sharjah': 'UAE',
        'riyadh': 'Saudi Arabia', 'jeddah': 'Saudi Arabia',
        'doha': 'Qatar', 'manama': 'Bahrain',
        'muscat': 'Oman', 'kuwait city': 'Kuwait'
    }
    
    def scrape(self, keyword: str = "developer", max_pages: int = 2) -> List[Dict]:
        """
        Scrape GulfTalent.com for jobs
        
        Args:
            keyword: Search keyword (developer, engineer, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = f"https://www.gulftalent.com/{keyword}-jobs"
        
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
        
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|position|listing|card'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'])
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company
        company_elem = card.find(string=re.compile(r'company|employer', re.I))
        if company_elem:
            job['company'] = company_elem.strip()[:50]
        
        # Location and country detection
        location_elem = card.find(string=re.compile(r'dubai|riyadh|doha|kuwait|abu dhabi|manama|muscat', re.I))
        if location_elem:
            location_text = location_elem.strip()[:50]
            job['location'] = location_text
            job['country'] = self._parse_gcc_country(location_text)
        else:
            job['country'] = 'GCC'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.gulftalent.com{href}"
        
        # Experience level
        job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type
        job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills (GCC-focused)
        gcc_skills = [
            'iot', 'embedded', 'python', 'plc', 'scada', 'aws',
            'azure', 'devops', 'docker', 'kubernetes', 'cybersecurity',
            'java', 'javascript', 'react', 'node', 'sql'
        ]
        job['skills'] = self._extract_skills(job['title'], gcc_skills)
        
        return self._add_metadata(job, 'GulfTalent')
    
    def _parse_gcc_country(self, text: str) -> str:
        """Parse GCC country from location text"""
        text_lower = text.lower()
        for city, country in self.GCC_CITIES.items():
            if city in text_lower:
                return country
        return 'GCC'
