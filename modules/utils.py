"""
Utility functions for job scraping
"""

import pandas as pd
from typing import List, Dict
from datetime import datetime


def jobs_to_dataframe(jobs: List[Dict]) -> pd.DataFrame:
    """
    Convert list of job dicts to pandas DataFrame
    
    Args:
        jobs: List of standardized job dictionaries
    
    Returns:
        DataFrame with standardized columns
    """
    if not jobs:
        return pd.DataFrame()
    
    df = pd.DataFrame(jobs)
    
    # Ensure all standard fields exist
    standard_fields = [
        'source', 'title', 'company', 'location', 'country',
        'experience_level', 'skills', 'salary_min', 'salary_max',
        'job_type', 'url', 'posted_date', 'scraped_at'
    ]
    
    for field in standard_fields:
        if field not in df.columns:
            df[field] = 'N/A'
    
    # Reorder columns
    df = df[standard_fields]
    
    # Clean data
    df['title'] = df['title'].str.strip()
    df = df[df['title'] != 'N/A']
    df = df.drop_duplicates(subset=['title', 'company', 'location'])
    
    return df


def save_jobs(jobs: List[Dict], output_path: str = "jobs", format: str = "csv"):
    """
    Save jobs to file
    
    Args:
        jobs: List of job dictionaries
        output_path: Output file path (without extension)
        format: Output format ('csv', 'json', or 'both')
    """
    df = jobs_to_dataframe(jobs)
    
    if df.empty:
        print("No jobs to save")
        return
    
    if format in ['csv', 'both']:
        csv_path = f"{output_path}.csv"
        df.to_csv(csv_path, index=False)
        print(f"Saved {len(df)} jobs to {csv_path}")
    
    if format in ['json', 'both']:
        json_path = f"{output_path}.json"
        df.to_json(json_path, orient='records', lines=True)
        print(f"Saved {len(df)} jobs to {json_path}")


def filter_by_skills(jobs: List[Dict], skills: List[str]) -> List[Dict]:
    """
    Filter jobs by required skills
    
    Args:
        jobs: List of job dictionaries
        skills: List of skills to filter by (e.g., ['python', 'iot', 'embedded'])
    
    Returns:
        Filtered list of jobs
    """
    filtered = []
    
    for job in jobs:
        job_skills = job.get('skills', '').lower()
        if any(skill.lower() in job_skills for skill in skills):
            filtered.append(job)
    
    return filtered


def filter_by_experience(jobs: List[Dict], level: str) -> List[Dict]:
    """
    Filter jobs by experience level
    
    Args:
        jobs: List of job dictionaries
        level: Experience level ('Entry Level', 'Junior', 'Mid Level', 'Senior')
    
    Returns:
        Filtered list of jobs
    """
    return [job for job in jobs if job.get('experience_level') == level]


def filter_by_country(jobs: List[Dict], countries: List[str]) -> List[Dict]:
    """
    Filter jobs by country
    
    Args:
        jobs: List of job dictionaries
        countries: List of countries (e.g., ['Tunisia', 'UAE', 'France'])
    
    Returns:
        Filtered list of jobs
    """
    return [job for job in jobs if job.get('country') in countries]


def get_stats(jobs: List[Dict]) -> Dict:
    """
    Get statistics about scraped jobs
    
    Args:
        jobs: List of job dictionaries
    
    Returns:
        Dictionary with statistics
    """
    if not jobs:
        return {}
    
    df = jobs_to_dataframe(jobs)
    
    stats = {
        'total_jobs': len(df),
        'by_source': df['source'].value_counts().to_dict(),
        'by_country': df['country'].value_counts().to_dict(),
        'by_experience': df['experience_level'].value_counts().to_dict(),
        'by_job_type': df['job_type'].value_counts().to_dict(),
        'scraped_at': datetime.now().isoformat()
    }
    
    return stats
