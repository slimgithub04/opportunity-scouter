"""
Dubizzle.com scraper for UAE jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class DubizzleScraper(BaseScraper):
    """Scraper for Dubizzle.com UAE job listings"""
    
    def scrape(self, keyword: str = "developer", location: str = "dubai", max_pages: int = 2) -> List[Dict]:
        """
        Scrape Dubizzle.com for UAE jobs
        
        Args:
            keyword: Search keyword (developer, engineer, etc.)
            location: UAE city (dubai, abu-dhabi, sharjah, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = f"https://dubai.dubizzle.com/jobs/{keyword}"
        
        for page in range(1, max_pages + 1):
            url = f"{base_url}?page={page}" if page > 1 else base_url
            
            try:
                resp = self.session.get(url, timeout=10)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup, location)
                self.jobs.extend(jobs)
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup, location: str) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Dubizzle specific selectors
        job_cards = soup.find_all(['li', 'div'], class_=re.compile(r'listing|card|item'))
        
        for card in job_cards:
            job = self._parse_job_card(card, location)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card, location: str) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|heading'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company (often not listed on Dubizzle)
        company_elem = card.find(['span', 'div'], class_=re.compile(r'company|seller'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        else:
            job['company'] = 'Private Employer'
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|area'))
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)[:50]
        else:
            job['location'] = location.title()
        
        job['country'] = 'UAE'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://dubai.dubizzle.com{href}"
        
        # Experience level
        job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type
        job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'Dubizzle')
