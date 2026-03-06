"""
Configuration for scraping service
"""

from typing import Dict, List

# Scraper registry mapping
SCRAPER_REGISTRY = {
    'jobs': {
        'tunisia': ['bayt', 'tanitjobs', 'emploi_tn', 'aneti', 'keejob'],
        'morocco': ['bayt'],
        'algeria': ['bayt'],
        'uae': ['bayt', 'gulftalent', 'naukrigulf', 'dubizzle'],
        'saudi': ['bayt', 'gulftalent', 'naukrigulf', 'haraj'],
        'qatar': ['bayt', 'gulftalent'],
        'kuwait': ['bayt', 'gulftalent'],
        'oman': ['bayt', 'gulftalent'],
        'bahrain': ['bayt', 'gulftalent'],
        'gcc': ['bayt', 'gulftalent', 'naukrigulf'],
        'maghreb': ['bayt'],
        'europe': ['eures'],
        'france': ['eures'],
        'germany': ['eures'],
    },
    'hackathons': {
        'global': ['devpost', 'mlh'],
        'all': ['devpost', 'mlh']
    },
    'competitions': {
        'global': ['kaggle'],
        'all': ['kaggle']
    },
    'opensource': {
        'global': ['github'],
        'all': ['github']
    },
    'events': {
        'global': ['eventbrite'],
        'all': ['eventbrite']
    }
}

# Region aliases
REGION_ALIASES = {
    'tunisia': ['tn', 'tunis', 'tunisia'],
    'morocco': ['ma', 'maroc', 'morocco'],
    'algeria': ['dz', 'algerie', 'algeria'],
    'uae': ['ae', 'emirates', 'dubai', 'uae'],
    'saudi': ['sa', 'saudi', 'saudi-arabia', 'ksa'],
    'qatar': ['qa', 'qatar', 'doha'],
    'kuwait': ['kw', 'kuwait'],
    'oman': ['om', 'oman'],
    'bahrain': ['bh', 'bahrain'],
    'gcc': ['gcc', 'gulf'],
    'maghreb': ['maghreb', 'north-africa'],
    'europe': ['eu', 'europe'],
    'france': ['fr', 'france'],
    'germany': ['de', 'germany'],
    'global': ['global', 'worldwide', 'all', 'international']
}

# Opportunity type aliases
TYPE_ALIASES = {
    'jobs': ['job', 'jobs', 'employment', 'work'],
    'hackathons': ['hackathon', 'hackathons', 'hack'],
    'competitions': ['competition', 'competitions', 'contest', 'contests'],
    'opensource': ['opensource', 'open-source', 'oss', 'github'],
    'events': ['event', 'events', 'conference', 'conferences']
}

# Default parameters
DEFAULT_MAX_RESULTS = 20
MAX_RESULTS_LIMIT = 100
DEFAULT_KEYWORD = "developer"

# API metadata
API_TITLE = "Opportunity Scout API"
API_DESCRIPTION = """
Multi-source opportunity discovery API for the Opportunity Scout platform.

## Features
- **Jobs**: Scrape from 10+ job sites across Tunisia, Maghreb, GCC, and Europe
- **Hackathons**: Devpost, MLH
- **Competitions**: Kaggle
- **Open Source**: GitHub projects and issues
- **Events**: Eventbrite conferences

## Regions Supported
- Tunisia, Morocco, Algeria (Maghreb)
- UAE, Saudi Arabia, Qatar, Kuwait, Oman, Bahrain (GCC)
- France, Germany (Europe)
- Global (Hackathons, Competitions, Open Source)
"""
API_VERSION = "1.0.0"

# Source metadata with detailed information
SOURCES_INFO = {
    'bayt': {
        'name': 'Bayt.com',
        'type': 'jobs',
        'regions': ['Tunisia', 'Morocco', 'Algeria', 'UAE', 'Saudi Arabia', 'Qatar', 'Kuwait', 'Oman', 'Bahrain'],
        'description': 'Leading job site in the Middle East and North Africa with 40,000+ employers',
        'strengths': [
            'Largest MENA job database',
            'Verified employers',
            'Salary insights',
            'Multi-language support (Arabic/English)'
        ],
        'best_for': 'Professional roles across all industries in MENA region',
        'url': 'https://www.bayt.com',
        'coverage': 'High - 1M+ active jobs'
    },
    'gulftalent': {
        'name': 'GulfTalent',
        'type': 'jobs',
        'regions': ['UAE', 'Saudi Arabia', 'Qatar', 'Kuwait', 'Oman', 'Bahrain'],
        'description': 'Specialized recruitment platform for GCC countries',
        'strengths': [
            'GCC-focused with local expertise',
            'Executive and senior roles',
            'Visa sponsorship info',
            'Salary benchmarks'
        ],
        'best_for': 'Mid to senior-level positions in GCC',
        'url': 'https://www.gulftalent.com',
        'coverage': 'Medium - 500K+ jobs'
    },
    'naukrigulf': {
        'name': 'NaukriGulf',
        'type': 'jobs',
        'regions': ['UAE', 'Saudi Arabia'],
        'description': 'Gulf extension of India\'s largest job portal',
        'strengths': [
            'Strong in IT and engineering',
            'Indian expat community focus',
            'Resume building tools',
            'Career advice resources'
        ],
        'best_for': 'IT, engineering, and technical roles in UAE/Saudi',
        'url': 'https://www.naukrigulf.com',
        'coverage': 'Medium - 300K+ jobs'
    },
    'dubizzle': {
        'name': 'Dubizzle',
        'type': 'jobs',
        'regions': ['UAE'],
        'description': 'UAE\'s largest classifieds platform with job listings',
        'strengths': [
            'Local UAE market focus',
            'Entry-level and SME jobs',
            'Direct employer contact',
            'Free to use'
        ],
        'best_for': 'Entry-level and local UAE opportunities',
        'url': 'https://dubai.dubizzle.com/jobs',
        'coverage': 'Medium - Local focus'
    },
    'haraj': {
        'name': 'Haraj.com.sa',
        'type': 'jobs',
        'regions': ['Saudi Arabia'],
        'description': 'Saudi Arabia\'s popular classifieds and job platform',
        'strengths': [
            'Local Saudi market',
            'Arabic language native',
            'SME and local businesses',
            'Community-driven'
        ],
        'best_for': 'Local Saudi opportunities and SMEs',
        'url': 'https://haraj.com.sa',
        'coverage': 'Medium - Saudi-specific'
    },
    'tanitjobs': {
        'name': 'TanitJobs',
        'type': 'jobs',
        'regions': ['Tunisia'],
        'description': 'Tunisia\'s leading job portal',
        'strengths': [
            'Largest Tunisian job database',
            'Local company partnerships',
            'French/Arabic support',
            'Graduate programs'
        ],
        'best_for': 'All job types in Tunisia',
        'url': 'https://www.tanitjobs.com',
        'coverage': 'High - Tunisia leader'
    },
    'emploi_tn': {
        'name': 'Emploi.tn',
        'type': 'jobs',
        'regions': ['Tunisia'],
        'description': 'Tunisian employment platform (3emeoie.tn)',
        'strengths': [
            'Local Tunisian focus',
            'Internship listings',
            'Entry-level opportunities',
            'University partnerships'
        ],
        'best_for': 'Students and entry-level in Tunisia',
        'url': 'https://www.emploi.tn',
        'coverage': 'Medium - Tunisia'
    },
    'keejob': {
        'name': 'Keejob',
        'type': 'jobs',
        'regions': ['Tunisia'],
        'description': 'Tunisian platform specializing in internships and PFE',
        'strengths': [
            'Internship specialist',
            'PFE (end-of-studies) projects',
            'Student-focused',
            'University connections'
        ],
        'best_for': 'Internships and PFE in Tunisia',
        'url': 'https://www.keejob.com',
        'coverage': 'Medium - Internship focus'
    },
    'aneti': {
        'name': 'ANETI',
        'type': 'jobs',
        'regions': ['Tunisia'],
        'description': 'Tunisia\'s National Employment and Independent Work Agency for public sector jobs',
        'strengths': [
            'Government official portal',
            'Public sector jobs',
            'Concours announcements',
            'Free services'
        ],
        'best_for': 'Public sector and government jobs in Tunisia',
        'url': 'https://www.emploi.nat.tn',
        'coverage': 'Low - Public sector only',
        'note': 'Site availability may vary. Alternative: emploi.nat.tn'
    },
    'eures': {
        'name': 'EURES',
        'type': 'jobs',
        'regions': ['France', 'Germany', 'Europe'],
        'description': 'European Job Mobility Portal',
        'strengths': [
            'Official EU portal',
            'Cross-border opportunities',
            'Visa/work permit info',
            'Multi-country search'
        ],
        'best_for': 'European job opportunities with mobility support',
        'url': 'https://ec.europa.eu/eures',
        'coverage': 'High - All EU countries'
    },
    'devpost': {
        'name': 'Devpost',
        'type': 'hackathons',
        'regions': ['Global'],
        'description': 'World\'s largest hackathon platform',
        'strengths': [
            'Largest hackathon database',
            'Virtual and in-person events',
            'Prize tracking',
            'Project showcase'
        ],
        'best_for': 'All types of hackathons globally',
        'url': 'https://devpost.com',
        'coverage': 'Very High - 1000+ active'
    },
    'mlh': {
        'name': 'Major League Hacking',
        'type': 'hackathons',
        'regions': ['Global'],
        'description': 'Official student hackathon league',
        'strengths': [
            'Student-focused',
            'Verified events',
            'Community support',
            'Seasonal leagues'
        ],
        'best_for': 'Student hackathons with community',
        'url': 'https://mlh.io',
        'coverage': 'High - 200+ events/year'
    },
    'kaggle': {
        'name': 'Kaggle',
        'type': 'competitions',
        'regions': ['Global'],
        'description': 'World\'s largest data science competition platform',
        'strengths': [
            'Data science focus',
            'Real prizes ($$$)',
            'Learning resources',
            'Community notebooks'
        ],
        'best_for': 'Data science and ML competitions',
        'url': 'https://www.kaggle.com',
        'coverage': 'High - 100+ active'
    },
    'github': {
        'name': 'GitHub',
        'type': 'opensource',
        'regions': ['Global'],
        'description': 'World\'s largest open-source platform',
        'strengths': [
            'Massive project database',
            'Good first issues',
            'Trending projects',
            'Contribution tracking'
        ],
        'best_for': 'Open-source contributions and learning',
        'url': 'https://github.com',
        'coverage': 'Very High - 100M+ repos'
    },
    'eventbrite': {
        'name': 'Eventbrite',
        'type': 'events',
        'regions': ['Global'],
        'description': 'Global event discovery and ticketing platform',
        'strengths': [
            'Tech conferences',
            'Networking events',
            'Online and in-person',
            'Easy registration'
        ],
        'best_for': 'Tech conferences and networking events',
        'url': 'https://www.eventbrite.com',
        'coverage': 'High - Global events'
    }
}

