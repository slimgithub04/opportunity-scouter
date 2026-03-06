"""
Keejob.com scraper for Tunisia internships
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class KeejobScraper(BaseScraper):
    """Scraper for Keejob.com Tunisia internship listings"""
    
    def scrape(self, keyword: str = "informatique", job_type: str = "stage", max_pages: int = 2) -> List[Dict]:
        """
        Scrape Keejob for internships and jobs
        
        Args:
            keyword: Search keyword (informatique, développeur, etc.)
            job_type: Job type filter ('stage', 'emploi', 'pfe')
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job/internship dictionaries
        """
        self.clear_jobs()
        base_url = "https://www.keejob.com/offres-emploi"
        
        for page in range(1, max_pages + 1):
            try:
                params = {
                    'keywords': keyword,
                    'type': job_type,
                    'page': page
                }
                
                resp = self.session.get(base_url, params=params, timeout=10)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup, job_type)
                self.jobs.extend(jobs)
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping Keejob page {page}: {e}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup, job_type: str) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Keejob specific selectors
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|offre|offer|listing'))
        
        for card in job_cards:
            job = self._parse_job_card(card, job_type)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card, job_type: str) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|intitule'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company
        company_elem = card.find(['span', 'div'], class_=re.compile(r'company|entreprise'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|ville'))
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)[:50]
        else:
            job['location'] = 'Tunisia'
        
        job['country'] = 'Tunisia'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.keejob.com{href}"
        
        # Job type based on search filter
        if job_type == 'stage' or 'pfe' in job_type.lower():
            job['job_type'] = 'Internship'
            job['experience_level'] = 'Entry Level'
        else:
            job['job_type'] = self._detect_job_type(job['title'])
            job['experience_level'] = self._detect_experience(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'Keejob')
