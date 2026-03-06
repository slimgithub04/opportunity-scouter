"""
ANETI (Tunisia) scraper for public sector jobs
"""

from bs4 import BeautifulSoup
import re
import time
from typing import List, Dict
from .base_scraper import BaseScraper


class AnetiScraper(BaseScraper):
    """Scraper for ANETI Tunisia job listings"""
    
    def scrape(self, keyword: str = "informatique", max_pages: int = 1) -> List[Dict]:
        """
        Scrape ANETI for Tunisian public sector jobs
        
        Args:
            keyword: Search keyword (informatique, ingénieur, etc.)
            max_pages: Number of pages to scrape
        
        Returns:
            List of standardized job dictionaries
        """
        self.clear_jobs()
        
        # Try multiple possible ANETI URLs
        possible_urls = [
            "https://www.emploi.nat.tn",  # Main employment portal
            "https://aneti.tn",
            "https://www.aneti.tn",
        ]
        
        working_url = None
        
        # Test which URL works
        for url in possible_urls:
            try:
                test_resp = self.session.get(url, timeout=5)
                if test_resp.status_code == 200:
                    working_url = url
                    print(f"✅ ANETI accessible at: {url}")
                    break
            except:
                continue
        
        if not working_url:
            print(f"⚠️ ANETI website not accessible")
            print(f"   Tried: {', '.join(possible_urls)}")
            print(f"   The site may be down or domain changed")
            print(f"   Returning empty results")
            return self.jobs
        
        base_url = f"{working_url}/offres-emploi"
        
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
                print(f"⚠️ Error scraping ANETI page {page}: {str(e)[:100]}")
                continue
        
        if self.jobs:
            print(f"✅ ANETI: {len(self.jobs)} jobs found")
        else:
            print(f"⚠️ ANETI: No jobs found (site structure may have changed)")
        
        return self.jobs
    
    def _parse_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse job listings from page"""
        jobs = []
        
        # ANETI specific selectors (adjust based on actual site structure)
        job_cards = soup.find_all(['div', 'article', 'tr'], class_=re.compile(r'offre|job|emploi|annonce'))
        
        for card in job_cards:
            job = self._parse_job_card(card)
            if job and job['title'] != 'N/A':
                jobs.append(job)
        
        return jobs
    
    def _parse_job_card(self, card) -> Dict:
        """Parse individual job card"""
        job = self._create_empty_job()
        
        # Title
        title_elem = card.find(['h2', 'h3', 'h4', 'a', 'td'], class_=re.compile(r'title|intitule|poste'))
        if not title_elem:
            title_elem = card.find(['h2', 'h3', 'h4', 'a'])
        
        if not title_elem:
            return None
        
        job['title'] = title_elem.get_text(strip=True)[:100]
        
        # Company/Employer
        company_elem = card.find(['span', 'div', 'td'], class_=re.compile(r'company|employeur|entreprise'))
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)[:50]
        else:
            job['company'] = 'Public Sector'  # ANETI default
        
        # Location (usually Tunisia)
        location_elem = card.find(['span', 'div', 'td'], class_=re.compile(r'location|lieu|gouvernorat'))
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
                job['url'] = f"https://www.aneti.nat.tn{href}"
        
        # Experience level (ANETI typically entry-level/concours)
        job['experience_level'] = 'Entry Level'
        
        # Job type (public sector = full-time)
        job['job_type'] = 'Full-time'
        
        # Skills
        job['skills'] = self._extract_skills(job['title'])
        
        return self._add_metadata(job, 'ANETI')
