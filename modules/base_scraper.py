"""
Base scraper class with shared functionality
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime
from typing import Dict, List, Optional
import time
import re
import random


class BaseScraper:
    """Base class for all job scrapers with anti-blocking measures"""
    
    STANDARD_FIELDS = {
        'source': str,
        'title': str,
        'company': str,
        'location': str,
        'country': str,
        'experience_level': str,
        'skills': str,
        'salary_min': str,
        'salary_max': str,
        'job_type': str,
        'url': str,
        'posted_date': str,
        'scraped_at': str
    }
    
    # Rotating User-Agents to avoid detection
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0'
    ]
    
    # Free proxy pool (optional - can be disabled if causing issues)
    PROXY_POOL = [
        # Add working proxies here if needed
        # {'http': 'http://proxy:port', 'https': 'http://proxy:port'},
    ]
    
    def __init__(self, use_proxies: bool = False):
        self.session = requests.Session()
        self.use_proxies = use_proxies and len(self.PROXY_POOL) > 0
        self._setup_retries()
        self._update_headers()
        self.jobs = []
    
    def _setup_retries(self):
        """Setup exponential backoff retry strategy"""
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[403, 429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def _update_headers(self, french_site: bool = False):
        """Update session headers with realistic browser headers"""
        lang = 'fr-FR,fr;q=0.9,en;q=0.8,ar;q=0.7' if french_site else 'en-US,en;q=0.9,fr;q=0.8,ar;q=0.7'
        
        self.session.headers.update({
            'User-Agent': random.choice(self.USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': lang,
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'Pragma': 'no-cache'
        })
    
    def _get_proxy(self) -> Optional[Dict]:
        """Get random proxy from pool"""
        if self.use_proxies and self.PROXY_POOL:
            return random.choice(self.PROXY_POOL)
        return None
    
    def _safe_request(self, url: str, french_site: bool = False, **kwargs):
        """Make a safe request with retries, delays, and anti-blocking measures"""
        max_retries = 3
        base_delay = 3
        
        for attempt in range(max_retries):
            try:
                # Human-like delay between requests
                if attempt > 0:
                    delay = base_delay * (attempt + 1) + random.uniform(1.0, 3.0)
                    time.sleep(delay)
                else:
                    time.sleep(random.uniform(2.0, 4.0))
                
                # Rotate headers on each attempt
                self._update_headers(french_site=french_site)
                
                # Get proxy if enabled
                proxy = self._get_proxy()
                if proxy:
                    kwargs['proxies'] = proxy
                
                # Make request
                response = self.session.get(url, timeout=15, **kwargs)
                
                # Check response
                if response.status_code == 200:
                    return response
                elif response.status_code == 403:
                    if attempt < max_retries - 1:
                        print(f"⚠️ 403 Forbidden (attempt {attempt + 1}/{max_retries}), rotating headers...")
                        continue
                    else:
                        print(f"❌ 403 Forbidden after {max_retries} attempts")
                        return None
                else:
                    response.raise_for_status()
                    return response
                
            except requests.exceptions.HTTPError as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ HTTP error {e.response.status_code if hasattr(e, 'response') else 'unknown'} (attempt {attempt + 1}/{max_retries})")
                    continue
                print(f"❌ Failed after {max_retries} attempts: {e}")
                return None
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Request error (attempt {attempt + 1}/{max_retries}): {str(e)[:50]}")
                    continue
                print(f"❌ Request failed: {e}")
                return None
        
        return None
    
    def _create_empty_job(self) -> Dict:
        """Create job dict with all fields set to N/A"""
        return {k: 'N/A' for k in self.STANDARD_FIELDS.keys()}
    
    def _detect_experience(self, text: str) -> str:
        """Standardize experience levels from text"""
        text_lower = text.lower()
        if any(x in text_lower for x in ['junior', 'fresher', 'entry', '0-2', 'stage']):
            return 'Entry Level'
        elif any(x in text_lower for x in ['senior', 'lead', 'principal', '5+', 'expert']):
            return 'Senior'
        elif any(x in text_lower for x in ['mid', '3-5', 'intermediate']):
            return 'Mid Level'
        return 'N/A'
    
    def _detect_job_type(self, text: str) -> str:
        """Detect job type from text"""
        text_lower = text.lower()
        if any(x in text_lower for x in ['freelance', 'contrat', 'contract', 'consultant']):
            return 'Contract'
        elif any(x in text_lower for x in ['internship', 'stage', 'intern']):
            return 'Internship'
        elif any(x in text_lower for x in ['part-time', 'part time', 'temps partiel']):
            return 'Part-time'
        return 'Full-time'
    
    def _extract_skills(self, text: str, skill_keywords: List[str] = None) -> str:
        """Extract skills from text using keyword matching"""
        if skill_keywords is None:
            skill_keywords = [
                'python', 'java', 'javascript', 'react', 'node', 'angular',
                'iot', 'embedded', 'mqtt', 'esp32', 'arduino',
                'aws', 'azure', 'docker', 'kubernetes', 'devops',
                'sql', 'mongodb', 'postgresql', 'mysql',
                'machine learning', 'ai', 'data science',
                'plc', 'scada', 'cybersecurity'
            ]
        
        text_lower = text.lower()
        found_skills = [skill for skill in skill_keywords if skill in text_lower]
        return ','.join(found_skills) if found_skills else 'N/A'
    
    def _safe_extract(self, container, tags: List[str], pattern: str) -> str:
        """Safe text extraction with regex fallback"""
        if not container:
            return 'N/A'
        
        for tag in tags:
            elem = container.find(tag, string=re.compile(pattern, re.I))
            if elem:
                return elem.get_text(strip=True)[:100]
        return 'N/A'
    
    def _add_metadata(self, job: Dict, source: str) -> Dict:
        """Add scraping metadata to job"""
        job['source'] = source
        job['scraped_at'] = datetime.now().isoformat()
        return job
    
    def scrape(self, **kwargs) -> List[Dict]:
        """Main scraping method - to be implemented by subclasses"""
        raise NotImplementedError("Subclasses must implement scrape()")
    
    def get_jobs(self) -> List[Dict]:
        """Return scraped jobs"""
        return self.jobs
    
    def clear_jobs(self):
        """Clear job list"""
        self.jobs = []
