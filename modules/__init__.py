"""
Job scraping modules for Opportunity Scout.
Each module handles scraping for a specific opportunity source.
"""

# Job Sites
from .bayt_scraper import BaytScraper
from .gulftalent_scraper import GulfTalentScraper
from .naukrigulf_scraper import NaukriGulfScraper
from .aneti_scraper import AnetiScraper
from .eures_scraper import EuresScraper
from .dubizzle_scraper import DubizzleScraper
from .haraj_scraper import HarajScraper
from .tanitjobs_scraper import TanitjobsScraper
from .emploi_tn_scraper import EmploiTnScraper
from .keejob_scraper import KeejobScraper

# Hackathons & Competitions
from .devpost_scraper import DevpostScraper
from .mlh_scraper import MLHScraper
from .kaggle_scraper import KaggleScraper

# Open Source & Projects
from .github_scraper import GitHubScraper

# Events & Conferences
from .eventbrite_scraper import EventbriteScraper

# Aggregator
from .opportunities_aggregator import OpportunitiesAggregator

__all__ = [
    # Job Sites
    'BaytScraper',
    'GulfTalentScraper',
    'NaukriGulfScraper',
    'AnetiScraper',
    'EuresScraper',
    'DubizzleScraper',
    'HarajScraper',
    'TanitjobsScraper',
    'EmploiTnScraper',
    'KeejobScraper',
    # Hackathons & Competitions
    'DevpostScraper',
    'MLHScraper',
    'KaggleScraper',
    # Open Source
    'GitHubScraper',
    # Events
    'EventbriteScraper',
    # Aggregator
    'OpportunitiesAggregator'
]
