"""
Tanitjobs.com scraper for Tunisia jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class TanitjobsScraper(BaseScraper):
    """Scraper for Tanitjobs.com Tunisia job listings"""
    
    def scrape(self, keyword: str = "informatique", max_pages: int = 2) -> List[Dict]:
        """
        Scrape Tanitjobs.com for Tunisian jobs
        
        Args:
            keyword: Search keyword (informatique, développeur, ingénieur, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        base_url = "https://www.tanitjobs.com/offres-emploi"
        
        print(f"🔍 Scraping Tanitjobs for '{keyword}' ({max_pages} pages)...")
        
        for page in range(1, max_pages + 1):
            try:
                params = {
                    'keywords': keyword,
                    'page': page
                }
                
                # Build URL with params
                url = f"{base_url}?keywords={keyword}&page={page}"
                
                # Use safe request method with French site headers and retries
                resp = self._safe_request(url, french_site=True)
                
                if not resp:
                    print(f"⚠️ Skipping Tanitjobs page {page} (blocked or failed)")
                    continue
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup)
                
                if jobs:
                    self.jobs.extend(jobs)
                    print(f"✅ Tanitjobs page {page}: found {len(jobs)} jobs")
                else:
                    print(f"⚠️ Tanitjobs page {page}: no jobs found")
                
            except Exception as e:
                print(f"❌ Error scraping Tanitjobs page {page}: {e}")
                continue
        
        print(f"✅ Tanitjobs scraping complete: {len(self.jobs)} total jobs")
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Tanitjobs specific selectors
        job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|offre|annonce|listing'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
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
        company_elem = card.find(['span', 'div'], class_=re.compile(r'company|entreprise|employeur'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|ville|gouvernorat'))
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)[:50]
        else:
            job['location'] = 'Tunis'
        
        job['country'] = 'Tunisia'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.tanitjobs.com{href}"
        
        # Experience level
        exp_elem = card.find(string=re.compile(r'expérience|experience|ans', re.I))
        if exp_elem:
            job['experience_level'] = self._detect_experience(exp_elem)
        else:
            job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type
        type_elem = card.find(string=re.compile(r'cdi|cdd|stage|freelance', re.I))
        if type_elem:
            type_text = type_elem.lower()
            if 'stage' in type_text:
                job['job_type'] = 'Internship'
            elif 'cdd' in type_text or 'freelance' in type_text:
                job['job_type'] = 'Contract'
            else:
                job['job_type'] = 'Full-time'
        else:
            job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'Tanitjobs')
