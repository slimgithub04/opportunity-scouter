"""
3emeoie.tn (Emploi.tn) scraper for Tunisia jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class EmploiTnScraper(BaseScraper):
    """Scraper for 3emeoie.tn (Emploi.tn) Tunisia job listings"""
    
    def scrape(self, keyword: str = "informatique", max_pages: int = 2) -> List[Dict]:
        """
        Scrape 3emeoie.tn for Tunisian jobs
        
        Args:
            keyword: Search keyword (informatique, développeur, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        
        # Try different URLs (SSL issues with some)
        possible_urls = [
            "https://emploi.nat.tn/offres-emploi",
            "http://www.emploi.tn/offres-emploi",  # HTTP fallback
        ]
        
        working_url = None
        for url in possible_urls:
            try:
                # Disable SSL verification for problematic sites
                test_resp = self.session.get(url, timeout=5, verify=False)
                if test_resp.status_code == 200:
                    working_url = url
                    break
            except:
                continue
        
        if not working_url:
            print(f"⚠️ Emploi.tn not accessible")
            return self.jobs
        
        for page in range(1, max_pages + 1):
            try:
                params = {
                    'q': keyword,
                    'page': page
                }
                
                # Disable SSL verification
                resp = self.session.get(working_url, params=params, timeout=10, verify=False)
                resp.raise_for_status()
                
                soup = BeautifulSoup(resp.text, 'html.parser')
                jobs = self._parse_page(soup)
                self.jobs.extend(jobs)
                
                time.sleep(2)
                
            except Exception as e:
                print(f"⚠️ Error scraping Emploi.tn page {page}: {str(e)[:80]}")
                continue
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # Emploi.tn specific selectors
        job_cards = soup.find_all(['div', 'article', 'li'], class_=re.compile(r'job|offre|offer|listing'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'h4', 'a'], class_=re.compile(r'title|titre|intitule'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'h4', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company
        company_elem = card.find(['span', 'div', 'p'], class_=re.compile(r'company|entreprise|recruteur'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        
        # Location
        location_elem = card.find(['span', 'div'], class_=re.compile(r'location|lieu|ville'))
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)[:50]
        else:
            # Try to find Tunisian cities in text
            text = card.get_text()
            cities = ['tunis', 'sfax', 'sousse', 'ariana', 'ben arous', 'nabeul']
            for city in cities:
                if city in text.lower():
                    job['location'] = city.title()
                    break
            if job['location'] == 'N/A':
                job['location'] = 'Tunisia'
        
        job['country'] = 'Tunisia'
        
        # URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('http'):
                job['url'] = href
            else:
                job['url'] = f"https://www.emploi.tn{href}"
        
        # Experience level
        job['experience_level'] = self._detect_experience(job['title'])
        
        # Job type (French terms)
        job_type_elem = card.find(string=re.compile(r'cdi|cdd|stage|temps plein|temps partiel', re.I))
        if job_type_elem:
            type_text = job_type_elem.lower()
            if 'stage' in type_text:
                job['job_type'] = 'Internship'
            elif 'cdd' in type_text:
                job['job_type'] = 'Contract'
            elif 'temps partiel' in type_text:
                job['job_type'] = 'Part-time'
            else:
                job['job_type'] = 'Full-time'
        else:
            job['job_type'] = self._detect_job_type(job['title'])
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'Emploi.tn')
