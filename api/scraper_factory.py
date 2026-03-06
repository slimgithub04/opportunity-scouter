"""
Factory for creating scraper instances
"""

from typing import Optional, List, Dict, Any
import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules import (
    BaytScraper, GulfTalentScraper, NaukriGulfScraper,
    AnetiScraper, EuresScraper, DubizzleScraper,
    HarajScraper, TanitjobsScraper, EmploiTnScraper,
    KeejobScraper, DevpostScraper, MLHScraper,
    KaggleScraper, GitHubScraper, EventbriteScraper
)

from modules.mock_data import get_sample_jobs, get_sample_hackathons


class ScraperFactory:
    """Factory for creating and managing scrapers"""
    
    # Scraper class mapping
    SCRAPERS = {
        'bayt': BaytScraper,
        'gulftalent': GulfTalentScraper,
        'naukrigulf': NaukriGulfScraper,
        'aneti': AnetiScraper,
        'eures': EuresScraper,
        'dubizzle': DubizzleScraper,
        'haraj': HarajScraper,
        'tanitjobs': TanitjobsScraper,
        'emploi_tn': EmploiTnScraper,
        'keejob': KeejobScraper,
        'devpost': DevpostScraper,
        'mlh': MLHScraper,
        'kaggle': KaggleScraper,
        'github': GitHubScraper,
        'eventbrite': EventbriteScraper
    }
    
    @classmethod
    def create_scraper(cls, source: str, **kwargs):
        """
        Create a scraper instance
        
        Args:
            source: Source name (e.g., 'bayt', 'devpost', 'github')
            **kwargs: Additional arguments for scraper initialization
        
        Returns:
            Scraper instance
        """
        scraper_class = cls.SCRAPERS.get(source.lower())
        if not scraper_class:
            raise ValueError(f"Unknown scraper source: {source}")
        
        # Special handling for scrapers that need credentials
        if source.lower() == 'kaggle':
            # Try to get Kaggle credentials from environment
            kaggle_user = os.getenv('KAGGLE_USERNAME')
            kaggle_key = os.getenv('KAGGLE_API_KEY')
            return scraper_class(username=kaggle_user, api_key=kaggle_key)
        elif source.lower() == 'github':
            # Try to get GitHub token from environment
            github_token = os.getenv('GITHUB_TOKEN')
            return scraper_class(token=github_token)
        
        return scraper_class(**kwargs)
    
    @classmethod
    def scrape_jobs(cls, source: str, region: str, keyword: str, max_results: int) -> List[Dict]:
        """Scrape jobs from a specific source with fallback to sample data"""
        try:
            scraper = cls.create_scraper(source)
            
            # Map region to scraper parameters
            if source == 'bayt':
                jobs = scraper.scrape(country=region, keyword=keyword, max_pages=max_results // 10 + 1)
            elif source in ['gulftalent', 'naukrigulf']:
                jobs = scraper.scrape(keyword=keyword, max_pages=max_results // 10 + 1)
            elif source == 'dubizzle':
                jobs = scraper.scrape(keyword=keyword, location=region, max_pages=max_results // 10 + 1)
            elif source == 'haraj':
                jobs = scraper.scrape(keyword=keyword, max_pages=max_results // 10 + 1)
            elif source in ['tanitjobs', 'emploi_tn', 'aneti', 'keejob']:
                jobs = scraper.scrape(keyword=keyword, max_pages=max_results // 10 + 1)
            elif source == 'eures':
                country_code = {'france': 'FR', 'germany': 'DE'}.get(region, 'FR')
                jobs = scraper.scrape(keyword=keyword, country=country_code, max_pages=max_results // 10 + 1)
            else:
                jobs = scraper.scrape(keyword=keyword)
            
            # If scraping failed or returned no results, use sample data
            if not jobs:
                print(f"⚠️ {source} returned no results, using sample data")
                jobs = get_sample_jobs(source, keyword, max_results)
            
            return jobs
            
        except Exception as e:
            print(f"⚠️ {source} scraper failed: {str(e)[:50]}, using sample data")
            return get_sample_jobs(source, keyword, max_results)
    
    @classmethod
    def scrape_hackathons(cls, source: str, keyword: Optional[str], max_results: int) -> List[Dict]:
        """Scrape hackathons from a specific source with fallback"""
        try:
            scraper = cls.create_scraper(source)
            
            if source == 'devpost':
                hackathons = scraper.scrape(status="open", keyword=keyword, max_results=max_results)
            elif source == 'mlh':
                hackathons = scraper.scrape(season="current")
            else:
                hackathons = []
            
            # Fallback to sample data if empty
            if not hackathons:
                print(f"⚠️ {source} returned no hackathons, using sample data")
                hackathons = get_sample_hackathons(source, max_results)
            
            return hackathons
            
        except Exception as e:
            print(f"⚠️ {source} scraper failed: {str(e)[:50]}, using sample data")
            return get_sample_hackathons(source, max_results)
    
    @classmethod
    def scrape_competitions(cls, source: str, keyword: Optional[str], max_results: int) -> List[Dict]:
        """Scrape competitions from a specific source"""
        scraper = cls.create_scraper(source)
        
        if source == 'kaggle':
            return scraper.scrape(category="all", status="active", max_results=max_results)
        else:
            return []
    
    @classmethod
    def scrape_opensource(cls, source: str, keyword: Optional[str], max_results: int) -> List[Dict]:
        """Scrape open-source projects from a specific source"""
        scraper = cls.create_scraper(source)
        
        if source == 'github':
            if keyword:
                return scraper.scrape_by_topic(topic=keyword, max_results=max_results)
            else:
                return scraper.scrape_trending(since="weekly")
        else:
            return []
    
    @classmethod
    def scrape_events(cls, source: str, keyword: Optional[str], max_results: int) -> List[Dict]:
        """Scrape events from a specific source"""
        scraper = cls.create_scraper(source)
        
        if source == 'eventbrite':
            return scraper.scrape(keyword=keyword or "technology", max_results=max_results)
        else:
            return []
