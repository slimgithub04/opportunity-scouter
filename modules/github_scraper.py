"""
GitHub scraper for open-source projects and competitions
"""

import requests
from typing import List, Dict
from datetime import datetime, timedelta


class GitHubScraper:
    """Scraper for GitHub repositories and open-source opportunities"""
    
    def __init__(self, token: str = None):
        """
        Initialize GitHub scraper
        
        Args:
            token: GitHub personal access token (optional, increases rate limit)
        """
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Opportunity-Scout-Scraper'
        })
        
        if token:
            self.session.headers['Authorization'] = f'token {token}'
        
        self.projects = []
    
    def scrape_trending(self, language: str = None, since: str = "daily") -> List[Dict]:
        """
        Scrape trending repositories
        
        Args:
            language: Programming language filter (python, javascript, etc.)
            since: Time period ('daily', 'weekly', 'monthly')
        
        Returns:
            List of trending projects
        """
        self.projects = []
        
        try:
            # GitHub trending (unofficial API)
            url = "https://api.github.com/search/repositories"
            
            # Calculate date for "created since"
            days_map = {'daily': 1, 'weekly': 7, 'monthly': 30}
            days = days_map.get(since, 7)
            since_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            query = f"created:>{since_date}"
            if language:
                query += f" language:{language}"
            
            params = {
                'q': query,
                'sort': 'stars',
                'order': 'desc',
                'per_page': 30
            }
            
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            
            data = resp.json()
            repos = data.get('items', [])
            
            for repo in repos:
                project = self._parse_repo(repo)
                self.projects.append(project)
        
        except Exception as e:
            print(f"Error scraping GitHub trending: {e}")
        
        return self.projects
    
    def scrape_by_topic(self, topic: str, max_results: int = 30) -> List[Dict]:
        """
        Search repositories by topic
        
        Args:
            topic: Topic to search (iot, machine-learning, web-development, etc.)
            max_results: Maximum number of results
        
        Returns:
            List of projects
        """
        self.projects = []
        
        try:
            url = "https://api.github.com/search/repositories"
            params = {
                'q': f"topic:{topic}",
                'sort': 'stars',
                'order': 'desc',
                'per_page': min(max_results, 100)
            }
            
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            
            data = resp.json()
            repos = data.get('items', [])
            
            for repo in repos[:max_results]:
                project = self._parse_repo(repo)
                self.projects.append(project)
        
        except Exception as e:
            print(f"Error scraping GitHub by topic: {e}")
        
        return self.projects
    
    def scrape_good_first_issues(self, language: str = None, max_results: int = 30) -> List[Dict]:
        """
        Find repositories with 'good first issue' labels
        
        Args:
            language: Programming language filter
            max_results: Maximum number of results
        
        Returns:
            List of beginner-friendly projects
        """
        self.projects = []
        
        try:
            url = "https://api.github.com/search/issues"
            
            query = "label:good-first-issue state:open"
            if language:
                query += f" language:{language}"
            
            params = {
                'q': query,
                'sort': 'created',
                'order': 'desc',
                'per_page': min(max_results, 100)
            }
            
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            
            data = resp.json()
            issues = data.get('items', [])
            
            for issue in issues[:max_results]:
                project = self._parse_issue(issue)
                self.projects.append(project)
        
        except Exception as e:
            print(f"Error scraping good first issues: {e}")
        
        return self.projects
    
    def _parse_repo(self, repo: Dict) -> Dict:
        """Parse repository data into standardized format"""
        return {
            'type': 'open-source',
            'source': 'GitHub',
            'title': repo.get('full_name', 'N/A'),
            'description': repo.get('description', 'N/A'),
            'organization': repo.get('owner', {}).get('login', 'N/A'),
            'language': repo.get('language', 'N/A'),
            'stars': repo.get('stargazers_count', 0),
            'forks': repo.get('forks_count', 0),
            'issues': repo.get('open_issues_count', 0),
            'topics': ','.join(repo.get('topics', [])),
            'url': repo.get('html_url', 'N/A'),
            'created_at': repo.get('created_at', 'N/A'),
            'updated_at': repo.get('updated_at', 'N/A'),
            'scraped_at': datetime.now().isoformat()
        }
    
    def _parse_issue(self, issue: Dict) -> Dict:
        """Parse issue data into standardized format"""
        return {
            'type': 'contribution-opportunity',
            'source': 'GitHub',
            'title': issue.get('title', 'N/A'),
            'description': issue.get('body', 'N/A')[:200],
            'repository': issue.get('repository_url', 'N/A').split('/')[-1],
            'labels': ','.join([l.get('name', '') for l in issue.get('labels', [])]),
            'url': issue.get('html_url', 'N/A'),
            'created_at': issue.get('created_at', 'N/A'),
            'scraped_at': datetime.now().isoformat()
        }
    
    def get_projects(self) -> List[Dict]:
        """Return scraped projects"""
        return self.projects
