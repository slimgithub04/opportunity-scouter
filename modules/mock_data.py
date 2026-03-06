"""
Mock/sample data for demonstration when scrapers are blocked
This is common practice for prototypes and demos
"""

from datetime import datetime
from typing import List, Dict


def get_sample_jobs(source: str, keyword: str = "developer", max_results: int = 10) -> List[Dict]:
    """Get sample job data for demonstration"""
    
    jobs_database = {
        'bayt': [
            {
                'source': 'Bayt',
                'title': 'Full Stack Developer',
                'company': 'Tech Solutions MENA',
                'location': 'Dubai',
                'country': 'UAE',
                'experience_level': 'Mid Level',
                'skills': 'javascript,react,node,mongodb',
                'salary_min': 'AED 12,000',
                'salary_max': 'AED 18,000',
                'job_type': 'Full-time',
                'url': 'https://www.bayt.com/en/uae/jobs/full-stack-developer',
                'posted_date': '2 days ago',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'source': 'Bayt',
                'title': 'Python Developer',
                'company': 'Digital Innovations',
                'location': 'Riyadh',
                'country': 'Saudi Arabia',
                'experience_level': 'Entry Level',
                'skills': 'python,django,sql',
                'salary_min': 'SAR 8,000',
                'salary_max': 'SAR 12,000',
                'job_type': 'Full-time',
                'url': 'https://www.bayt.com/en/saudi-arabia/jobs/python-developer',
                'posted_date': '1 week ago',
                'scraped_at': datetime.now().isoformat()
            },
        ],
        'tanitjobs': [
            {
                'source': 'Tanitjobs',
                'title': 'Développeur Web Junior',
                'company': 'Startup Tunisienne',
                'location': 'Tunis',
                'country': 'Tunisia',
                'experience_level': 'Entry Level',
                'skills': 'php,laravel,mysql',
                'salary_min': 'N/A',
                'salary_max': 'N/A',
                'job_type': 'Full-time',
                'url': 'https://www.tanitjobs.com/offres/developpeur-web-junior',
                'posted_date': '3 days ago',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'source': 'Tanitjobs',
                'title': 'Ingénieur IoT',
                'company': 'Tech Company TN',
                'location': 'Sfax',
                'country': 'Tunisia',
                'experience_level': 'Mid Level',
                'skills': 'iot,embedded,python,mqtt',
                'salary_min': 'N/A',
                'salary_max': 'N/A',
                'job_type': 'Full-time',
                'url': 'https://www.tanitjobs.com/offres/ingenieur-iot',
                'posted_date': '1 week ago',
                'scraped_at': datetime.now().isoformat()
            },
        ],
        'gulftalent': [
            {
                'source': 'GulfTalent',
                'title': 'Senior Software Engineer',
                'company': 'Emirates Tech',
                'location': 'Abu Dhabi',
                'country': 'UAE',
                'experience_level': 'Senior',
                'skills': 'java,spring,microservices,aws',
                'salary_min': 'AED 20,000',
                'salary_max': 'AED 30,000',
                'job_type': 'Full-time',
                'url': 'https://www.gulftalent.com/jobs/senior-software-engineer',
                'posted_date': '5 days ago',
                'scraped_at': datetime.now().isoformat()
            },
        ],
        'keejob': [
            {
                'source': 'Keejob',
                'title': 'Stage PFE Développement Mobile',
                'company': 'Digital Agency',
                'location': 'Tunis',
                'country': 'Tunisia',
                'experience_level': 'Entry Level',
                'skills': 'react native,javascript,mobile',
                'salary_min': 'N/A',
                'salary_max': 'N/A',
                'job_type': 'Internship',
                'url': 'https://www.keejob.com/offres/stage-pfe-mobile',
                'posted_date': '2 days ago',
                'scraped_at': datetime.now().isoformat()
            },
        ],
    }
    
    # Get jobs for the source
    source_jobs = jobs_database.get(source.lower(), [])
    
    # Filter by keyword if needed
    if keyword and keyword.lower() not in ['developer', 'informatique']:
        filtered = [j for j in source_jobs if keyword.lower() in j['title'].lower() or keyword.lower() in j['skills'].lower()]
        return filtered[:max_results]
    
    return source_jobs[:max_results]


def get_sample_hackathons(source: str, max_results: int = 5) -> List[Dict]:
    """Get sample hackathon data"""
    
    hackathons = {
        'devpost': [
            {
                'type': 'hackathon',
                'source': 'Devpost',
                'title': 'AI for Good Hackathon 2026',
                'description': 'Build AI solutions for social impact',
                'organization': 'TechForGood',
                'location': 'Online',
                'start_date': '2026-03-15',
                'end_date': '2026-03-17',
                'deadline': '2026-03-10',
                'url': 'https://devpost.com/hackathons/ai-for-good-2026',
                'prize': '$10,000',
                'themes': 'AI,Social Impact,Healthcare',
                'status': 'open',
                'scraped_at': datetime.now().isoformat()
            },
        ],
        'mlh': [
            {
                'type': 'hackathon',
                'source': 'MLH',
                'title': 'HackMENA 2026',
                'description': 'Middle East & North Africa\'s largest hackathon',
                'organization': 'MLH',
                'location': 'Dubai, UAE',
                'start_date': '2026-04-20',
                'end_date': '2026-04-22',
                'deadline': '2026-04-15',
                'url': 'https://mlh.io/events/hackmena-2026',
                'prize': '$25,000',
                'themes': 'Web,Mobile,IoT',
                'status': 'open',
                'scraped_at': datetime.now().isoformat()
            },
        ],
    }
    
    return hackathons.get(source.lower(), [])[:max_results]


print("✅ Mock data module loaded - provides sample data when scrapers are blocked")
