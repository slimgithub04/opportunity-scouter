"""
Kaggle scraper for competitions using official Kaggle API
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
import json


class KaggleScraper:
    """Scraper for Kaggle competitions using official Kaggle package"""
    
    def __init__(self, username: str = None, api_key: str = None):
        """
        Initialize Kaggle scraper
        
        Args:
            username: Kaggle username (optional, will use env vars if not provided)
            api_key: Kaggle API key (optional, will use env vars if not provided)
        """
        self.username = username or os.getenv('KAGGLE_USERNAME')
        self.api_key = api_key or os.getenv('KAGGLE_API_KEY')
        self.competitions = []
        self.api_available = False
        
        # Setup Kaggle API credentials
        if self.username and self.api_key:
            self._setup_kaggle_credentials()
    
    def _setup_kaggle_credentials(self):
        """Setup Kaggle API credentials"""
        try:
            # Validate credential format
            if not self.username or not self.api_key:
                print(f"⚠️ Missing Kaggle credentials")
                self.api_available = False
                return
            
            # Check if API key looks valid (should be ~40 chars, not start with KGAT_)
            if self.api_key.startswith('KGAT_'):
                print(f"⚠️ Invalid API key format detected")
                print(f"   Your key starts with 'KGAT_' which is a newer token format")
                print(f"   The Kaggle Python API requires the legacy API key format")
                print(f"   ")
                print(f"   📝 To get the correct credentials:")
                print(f"   1. Go to https://www.kaggle.com/settings")
                print(f"   2. Scroll to 'API' section")
                print(f"   3. Click 'Create New API Token'")
                print(f"   4. Download kaggle.json")
                print(f"   5. Open kaggle.json and copy the 'key' value (NOT the KGAT_ token)")
                print(f"   6. Update .env with: KAGGLE_API_KEY=<key_from_kaggle_json>")
                print(f"   ")
                print(f"   Using sample competitions as fallback...")
                self.api_available = False
                return
            
            # Create .kaggle directory if it doesn't exist
            kaggle_dir = os.path.expanduser('~/.kaggle')
            os.makedirs(kaggle_dir, exist_ok=True)
            
            # Write credentials to kaggle.json
            kaggle_json_path = os.path.join(kaggle_dir, 'kaggle.json')
            credentials = {
                'username': self.username,
                'key': self.api_key
            }
            
            with open(kaggle_json_path, 'w') as f:
                json.dump(credentials, f)
            
            # Set proper permissions (required by Kaggle API)
            try:
                os.chmod(kaggle_json_path, 0o600)
            except:
                pass  # Windows doesn't support chmod the same way
            
            # Try to import kaggle API
            try:
                from kaggle import api
                api.authenticate()
                self.api = api
                self.api_available = True
                print(f"✅ Kaggle API authenticated successfully")
            except ImportError:
                print(f"⚠️ Kaggle package not installed. Run: pip install kaggle")
                self.api_available = False
            except Exception as e:
                error_msg = str(e)
                print(f"⚠️ Kaggle API authentication failed: {error_msg}")
                
                if '401' in error_msg or 'Unauthorized' in error_msg:
                    print(f"   → Invalid or expired API credentials")
                    print(f"   → Download fresh kaggle.json from https://www.kaggle.com/settings")
                elif '403' in error_msg or 'Forbidden' in error_msg:
                    print(f"   → Access denied - check account permissions")
                else:
                    print(f"   → This may be due to network/firewall issues")
                
                print(f"   → Using sample competitions as fallback")
                self.api_available = False
                
        except Exception as e:
            print(f"⚠️ Failed to setup Kaggle credentials: {e}")
            self.api_available = False
    
    def scrape(self, category: str = "all", status: str = "active", max_results: int = 30) -> List[Dict]:
        """
        Scrape Kaggle competitions using official API
        
        Args:
            category: Competition category ('all', 'featured', 'research', 'playground', 'getting-started')
            status: Competition status ('active', 'completed', 'upcoming', 'all')
            max_results: Maximum number of results
        
        Returns:
            List of standardized competition dictionaries
        """
        self.competitions = []
        
        print(f"🔍 Scraping Kaggle competitions...")
        
        if not self.api_available:
            print(f"⚠️ Kaggle API not available, returning sample competitions")
            return self._get_sample_competitions(max_results)
        
        try:
            # Use official Kaggle API
            print(f"🔑 Using official Kaggle API...")
            
            # Get competitions list
            # group parameter: 'general', 'entered', 'inClass'
            # category parameter: 'all', 'featured', 'research', 'recruitment', 'gettingStarted', 'masters', 'playground'
            # sortBy parameter: 'grouped', 'prize', 'earliestDeadline', 'latestDeadline', 'numberOfTeams', 'recentlyCreated'
            
            competitions_list = self.api.competitions_list(
                group='general',
                category=category if category != 'all' else None,
                sort_by='latestDeadline',
                page=1
            )
            
            count = 0
            for comp in competitions_list:
                if count >= max_results:
                    break
                
                # Filter by status if specified
                if status != 'all':
                    comp_status = self._determine_status(comp)
                    if comp_status != status:
                        continue
                
                competition = self._parse_competition(comp)
                self.competitions.append(competition)
                count += 1
            
            print(f"✅ Kaggle API: {len(self.competitions)} competitions found")
            
        except Exception as e:
            print(f"❌ Kaggle API error: {e}")
            print(f"⚠️ Falling back to sample competitions")
            self.competitions = self._get_sample_competitions(max_results)
        
        return self.competitions
    
    def _parse_competition(self, comp) -> Dict:
        """Parse competition object from Kaggle API"""
        try:
            # Kaggle API returns competition objects with attributes
            return {
                'type': 'competition',
                'source': 'Kaggle',
                'title': comp.title if hasattr(comp, 'title') else comp.get('title', 'N/A'),
                'description': comp.description if hasattr(comp, 'description') else comp.get('description', 'N/A'),
                'organization': comp.organizationName if hasattr(comp, 'organizationName') else comp.get('organizationName', 'Kaggle'),
                'category': comp.category if hasattr(comp, 'category') else comp.get('category', 'N/A'),
                'reward': comp.reward if hasattr(comp, 'reward') else comp.get('reward', 'N/A'),
                'team_count': comp.teamCount if hasattr(comp, 'teamCount') else comp.get('teamCount', 0),
                'deadline': str(comp.deadline) if hasattr(comp, 'deadline') else comp.get('deadline', 'N/A'),
                'url': f"https://www.kaggle.com/c/{comp.ref if hasattr(comp, 'ref') else comp.get('ref', '')}",
                'tags': ','.join(comp.tags) if hasattr(comp, 'tags') and comp.tags else 'N/A',
                'status': self._determine_status(comp),
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"⚠️ Error parsing competition: {e}")
            return None
    
    def _determine_status(self, comp) -> str:
        """Determine competition status"""
        try:
            # Check if competition has enabledDate and deadline
            if hasattr(comp, 'enabledDate') and comp.enabledDate:
                enabled = datetime.fromisoformat(str(comp.enabledDate).replace('Z', '+00:00'))
                if enabled > datetime.now():
                    return 'upcoming'
            
            if hasattr(comp, 'deadline') and comp.deadline:
                deadline = datetime.fromisoformat(str(comp.deadline).replace('Z', '+00:00'))
                if deadline < datetime.now():
                    return 'completed'
            
            return 'active'
        except:
            return 'active'
    
    def _get_sample_competitions(self, max_results: int = 5) -> List[Dict]:
        """Return sample Kaggle competitions (fallback when API unavailable)"""
        samples = [
            {
                'type': 'competition',
                'source': 'Kaggle',
                'title': 'Titanic - Machine Learning from Disaster',
                'description': 'Start here! Predict survival on the Titanic and learn ML basics',
                'organization': 'Kaggle',
                'category': 'Getting Started',
                'reward': 'Knowledge',
                'team_count': 15000,
                'deadline': 'Ongoing',
                'url': 'https://www.kaggle.com/c/titanic',
                'tags': 'binary classification,beginner,python',
                'status': 'active',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'type': 'competition',
                'source': 'Kaggle',
                'title': 'House Prices - Advanced Regression Techniques',
                'description': 'Predict sales prices and practice feature engineering, data cleaning, and regression',
                'organization': 'Kaggle',
                'category': 'Getting Started',
                'reward': 'Knowledge',
                'team_count': 5000,
                'deadline': 'Ongoing',
                'url': 'https://www.kaggle.com/c/house-prices-advanced-regression-techniques',
                'tags': 'regression,feature engineering,data cleaning',
                'status': 'active',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'type': 'competition',
                'source': 'Kaggle',
                'title': 'Digit Recognizer',
                'description': 'Learn computer vision fundamentals with the famous MNIST dataset',
                'organization': 'Kaggle',
                'category': 'Getting Started',
                'reward': 'Knowledge',
                'team_count': 3000,
                'deadline': 'Ongoing',
                'url': 'https://www.kaggle.com/c/digit-recognizer',
                'tags': 'computer vision,classification,deep learning',
                'status': 'active',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'type': 'competition',
                'source': 'Kaggle',
                'title': 'Natural Language Processing with Disaster Tweets',
                'description': 'Predict which Tweets are about real disasters and which ones are not',
                'organization': 'Kaggle',
                'category': 'Getting Started',
                'reward': 'Knowledge',
                'team_count': 2000,
                'deadline': 'Ongoing',
                'url': 'https://www.kaggle.com/c/nlp-getting-started',
                'tags': 'nlp,text classification,beginner',
                'status': 'active',
                'scraped_at': datetime.now().isoformat()
            },
            {
                'type': 'competition',
                'source': 'Kaggle',
                'title': 'Store Sales - Time Series Forecasting',
                'description': 'Use machine learning to predict grocery sales',
                'organization': 'Kaggle',
                'category': 'Playground',
                'reward': 'Knowledge',
                'team_count': 1500,
                'deadline': 'Ongoing',
                'url': 'https://www.kaggle.com/c/store-sales-time-series-forecasting',
                'tags': 'time series,forecasting,regression',
                'status': 'active',
                'scraped_at': datetime.now().isoformat()
            },
        ]
        
        print(f"📋 Returning {min(max_results, len(samples))} sample Kaggle competitions")
        print(f"   Note: These are popular ongoing competitions")
        print(f"   For live data, update Kaggle API credentials at https://www.kaggle.com/settings")
        
        return samples[:max_results]
    
    def get_competitions(self) -> List[Dict]:
        """Return scraped competitions"""
        return self.competitions
