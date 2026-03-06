"""
EURES (European Employment Services) scraper for EU jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class EuresScraper(BaseScraper):
    """Scraper for EURES job listings (EU focus)"""
    
    def scrape(self, keyword: str = "developer", country: str = "FR", max_pages: int = 1) -> List[Dict]:
        """
        Scrape EURES for European jobs
        
        Args:
            keyword: Search keyword (developer, engineer, etc.)
            country: Country code (FR, DE, IT, ES, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = "https://ec.europa.eu/eures/eures-searchengine/page/main"
        
        for page in range(1, max_pages + 1):
            try:
                params = {
                    'lang': 'en',
                    'keywords': keyword,
                    'location': country,
                    'page': page - 1  # EURES uses 0-based pagination
                }
                
                resp = self.session.get(base_url, params=params, timeout=15)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup, country)
                self.jobs.extend(jobs)
                
                time.sleep(3)  # EURES might be slower
                
            except Exception as e:
                print(f"Error scraping EURES page {page}: {e}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup, country: str) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # EURES specific selectors
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'result|job|vacancy'))
        
        for card in job_cards:
            job = self._parse_job_card(card, country)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card, country: str) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|job'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Employer
        employer_elem = card.find(['span', 'div'], class_=re.compile(r'employer|company'))
        if employer_elem:
            job['company'] = employer_elem.get_text(strip=True)[:50]
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|city'))
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)[:50]
        
        # Country mapping
        country_map = {
            'FR': 'France', 'DE': 'Germany', 'IT': 'Italy',
            'ES': 'Spain', 'NL': 'Netherlands', 'BE': 'Belgium',
            'PT': 'Portugal', 'PL': 'Poland', 'SE': 'Sweden'
        }
        job['country'] = country_map.get(country, country)
        
        # Experience level
        exp_elem = card.find(string=re.compile(r'experience|years', re.I))
        if exp_elem:
            job['experience_level'] = self._detect_experience(exp_elem)
        else:
            job['experience_level'] = self._detect_experience(job['title'])
        
        # Skills (EURES might have structured skills)
        skills_elem = card.find(['div', 'ul'], class_=re.compile(r'skill|competence'))
        if skills_elem:
            skills_list = [s.get_text(strip=True) for s in skills_elem.find_all(['li', 'span'])]
            job['skills'] = ','.join(skills_list[:5]) if skills_list else 'N/A'
        else:
            job['skills'] = self._extract_skills(job['title'])
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://ec.europa.eu{href}"
        
        # Job type
        job['job_type'] = self._detect_job_type(job['title'])
        
        return self._add_metadata(job, 'EURES')
