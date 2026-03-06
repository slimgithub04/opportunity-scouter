"""
Unified opportunities aggregator for Opportunity Scout.
Combines jobs, hackathons, internships, competitions, and events.
"""

from typing import List, Dict
from datetime import datetime
import pandas as pd


class OpportunitiesAggregator:
    """
    Aggregates all opportunity types from multiple sources
    """
    
    def __init__(self):
        self.opportunities = []
    
    def add_jobs(self, jobs: List[Dict]):
        """Add job opportunities"""
        for job in jobs:
            job['opportunity_type'] = 'job'
            self.opportunities.append(job)
    
    def add_hackathons(self, hackathons: List[Dict]):
        """Add hackathon opportunities"""
        for hackathon in hackathons:
            hackathon['opportunity_type'] = 'hackathon'
            self.opportunities.append(hackathon)
    
    def add_competitions(self, competitions: List[Dict]):
        """Add competition opportunities"""
        for comp in competitions:
            comp['opportunity_type'] = 'competition'
            self.opportunities.append(comp)
    
    def add_opensource(self, projects: List[Dict]):
        """Add open-source contribution opportunities"""
        for project in projects:
            project['opportunity_type'] = 'open-source'
            self.opportunities.append(project)
    
    def add_events(self, events: List[Dict]):
        """Add conference/event opportunities"""
        for event in events:
            event['opportunity_type'] = 'event'
            self.opportunities.append(event)
    
    def filter_by_type(self, opp_type: str) -> List[Dict]:
        """
        Filter opportunities by type
        
        Args:
            opp_type: Type ('job', 'hackathon', 'competition', 'open-source', 'event')
        
        Returns:
            Filtered list
        """
        return [o for o in self.opportunities if o.get('opportunity_type') == opp_type]
    
    def filter_by_skills(self, skills: List[str]) -> List[Dict]:
        """
        Filter opportunities by required skills
        
        Args:
            skills: List of skills (e.g., ['python', 'iot', 'react'])
        
        Returns:
            Filtered list
        """
        filtered = []
        for opp in self.opportunities:
            # Check in multiple fields
            searchable_text = ' '.join([
                str(opp.get('title', '')),
                str(opp.get('description', '')),
                str(opp.get('skills', '')),
                str(opp.get('themes', '')),
                str(opp.get('topics', '')),
                str(opp.get('tags', ''))
            ]).lower()
            
            if any(skill.lower() in searchable_text for skill in skills):
                filtered.append(opp)
        
        return filtered
    
    def filter_by_location(self, locations: List[str]) -> List[Dict]:
        """
        Filter opportunities by location
        
        Args:
            locations: List of locations (e.g., ['Tunisia', 'UAE', 'Online'])
        
        Returns:
            Filtered list
        """
        filtered = []
        for opp in self.opportunities:
            location = str(opp.get('location', '')).lower()
            country = str(opp.get('country', '')).lower()
            
            if any(loc.lower() in location or loc.lower() in country for loc in locations):
                filtered.append(opp)
        
        return filtered
    
    def filter_entry_level(self) -> List[Dict]:
        """
        Filter for entry-level opportunities
        
        Returns:
            Entry-level opportunities
        """
        entry_keywords = ['entry', 'junior', 'intern', 'graduate', 'fresh', 'débutant', 'stage']
        
        filtered = []
        for opp in self.opportunities:
            # Jobs with experience level
            if opp.get('experience_level') == 'Entry Level':
                filtered.append(opp)
                continue
            
            # Check title/description for entry-level keywords
            searchable = ' '.join([
                str(opp.get('title', '')),
                str(opp.get('description', ''))
            ]).lower()
            
            if any(keyword in searchable for keyword in entry_keywords):
                filtered.append(opp)
        
        return filtered
    
    def rank_by_relevance(self, profile: Dict) -> List[Dict]:
        """
        Rank opportunities by relevance to student profile
        
        Args:
            profile: Student profile dict with 'skills', 'interests', 'location', etc.
        
        Returns:
            Ranked list of opportunities
        """
        student_skills = [s.lower() for s in profile.get('skills', [])]
        student_interests = [i.lower() for i in profile.get('interests', [])]
        preferred_locations = [l.lower() for l in profile.get('locations', [])]
        
        scored_opps = []
        
        for opp in self.opportunities:
            score = 0
            
            # Skill matching (highest weight)
            searchable = ' '.join([
                str(opp.get('title', '')),
                str(opp.get('skills', '')),
                str(opp.get('themes', '')),
                str(opp.get('topics', ''))
            ]).lower()
            
            skill_matches = sum(1 for skill in student_skills if skill in searchable)
            score += skill_matches * 3
            
            # Interest matching
            interest_matches = sum(1 for interest in student_interests if interest in searchable)
            score += interest_matches * 2
            
            # Location matching
            location = str(opp.get('location', '')).lower()
            country = str(opp.get('country', '')).lower()
            if any(loc in location or loc in country for loc in preferred_locations):
                score += 1
            
            # Boost for entry-level if student is beginner
            if profile.get('experience_level') == 'beginner':
                if opp.get('experience_level') == 'Entry Level':
                    score += 2
            
            scored_opps.append((score, opp))
        
        # Sort by score descending
        scored_opps.sort(key=lambda x: x[0], reverse=True)
        
        return [opp for score, opp in scored_opps]
    
    def get_stats(self) -> Dict:
        """Get statistics about opportunities"""
        df = pd.DataFrame(self.opportunities)
        
        if df.empty:
            return {}
        
        stats = {
            'total': len(df),
            'by_type': df['opportunity_type'].value_counts().to_dict() if 'opportunity_type' in df.columns else {},
            'by_source': df['source'].value_counts().to_dict() if 'source' in df.columns else {},
            'scraped_at': datetime.now().isoformat()
        }
        
        return stats
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert opportunities to DataFrame"""
        return pd.DataFrame(self.opportunities)
    
    def save(self, output_path: str = "opportunities", format: str = "csv"):
        """
        Save opportunities to file
        
        Args:
            output_path: Output file path (without extension)
            format: Output format ('csv', 'json', or 'both')
        """
        df = self.to_dataframe()
        
        if df.empty:
            print("No opportunities to save")
            return
        
        if format in ['csv', 'both']:
            csv_path = f"{output_path}.csv"
            df.to_csv(csv_path, index=False)
            print(f"Saved {len(df)} opportunities to {csv_path}")
        
        if format in ['json', 'both']:
            json_path = f"{output_path}.json"
            df.to_json(json_path, orient='records', lines=True)
            print(f"Saved {len(df)} opportunities to {json_path}")
    
    def clear(self):
        """Clear all opportunities"""
        self.opportunities = []
    
    def get_all(self) -> List[Dict]:
        """Get all opportunities"""
        return self.opportunities
