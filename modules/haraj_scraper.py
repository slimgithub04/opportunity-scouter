"""
Haraj.com.sa scraper for Saudi Arabia jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class HarajScraper(BaseScraper):
    """Scraper for Haraj.com.sa Saudi Arabia job listings"""
    
    def scrape(self, keyword: str = "مطور", max_pages: int = 2) -> List[Dict]:
        """
        Scrape Haraj.com.sa for Saudi jobs
        
        Args:
            keyword: Search keyword (Arabic preferred: مطور, مهندس, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = "https://haraj.com.sa/tags"
        
        for page in range(1, max_pages + 1):
            try:
                params = {
                    'search': keyword,
                    'page': page
                }
                
                resp = self.session.get(base_url, params=params, timeout=10)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup)
                self.jobs.extend(jobs)
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping Haraj page {page}: {e}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Haraj specific selectors (Arabic site)
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'post|ad|listing'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'h4', 'a'])
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company (often not listed)
        company_elem = card.find(['span', 'div'], class_=re.compile(r'user|seller|company'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        else:
            job['company'] = 'Private Employer'
        
        # Location (Saudi cities)
        location_elem = card.find(string=re.compile(r'riyadh|jeddah|dammam|mecca|medina|الرياض|جدة', re.I))
        if location_elem:
            location_text = location_elem.strip()[:50]
            job['location'] = location_text
        else:
            job['location'] = 'Saudi Arabia'
        
        job['country'] = 'Saudi Arabia'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://haraj.com.sa{href}"
        
        # Experience level
        job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type
        job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'Haraj')
