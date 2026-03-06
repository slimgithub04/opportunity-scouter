"""
Pydantic models for API requests and responses
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class OpportunityType(str, Enum):
    """Opportunity types"""
    jobs = "jobs"
    hackathons = "hackathons"
    competitions = "competitions"
    opensource = "opensource"
    events = "events"


class Region(str, Enum):
    """Supported regions"""
    # Maghreb
    tunisia = "tunisia"
    morocco = "morocco"
    algeria = "algeria"
    maghreb = "maghreb"
    
    # GCC
    uae = "uae"
    saudi = "saudi"
    qatar = "qatar"
    kuwait = "kuwait"
    oman = "oman"
    bahrain = "bahrain"
    gcc = "gcc"
    
    # Europe
    france = "france"
    germany = "germany"
    europe = "europe"
    
    # Global
    global_region = "global"
    all_regions = "all"


class ScrapeRequest(BaseModel):
    """Request model for scraping"""
    opportunity_type: OpportunityType = Field(..., description="Type of opportunity to scrape")
    region: Optional[str] = Field("all", description="Region to scrape from")
    sources: Optional[List[str]] = Field(None, description="Specific sources to scrape (leave empty for all)")
    keyword: Optional[str] = Field("developer", description="Search keyword")
    max_results: Optional[int] = Field(20, ge=1, le=100, description="Maximum results per source")
    
    class Config:
        json_schema_extra = {
            "example": {
                "opportunity_type": "jobs",
                "region": "tunisia",
                "sources": ["bayt", "tanitjobs"],
                "keyword": "developer",
                "max_results": 20
            }
        }


class FilterRequest(BaseModel):
    """Request model for filtering opportunities"""
    skills: Optional[List[str]] = Field(None, description="Filter by skills")
    locations: Optional[List[str]] = Field(None, description="Filter by locations")
    experience_level: Optional[str] = Field(None, description="Filter by experience level")
    entry_level_only: Optional[bool] = Field(False, description="Show only entry-level opportunities")


class OpportunityResponse(BaseModel):
    """Response model for opportunities"""
    success: bool
    count: int
    opportunities: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "count": 15,
                "opportunities": [
                    {
                        "type": "job",
                        "source": "Bayt_Tunisia",
                        "title": "Software Developer",
                        "company": "Tech Company",
                        "location": "Tunis",
                        "country": "Tunisia",
                        "url": "https://..."
                    }
                ],
                "metadata": {
                    "opportunity_type": "jobs",
                    "region": "tunisia",
                    "sources_used": ["bayt", "tanitjobs"],
                    "scraped_at": "2026-02-28T10:30:00"
                }
            }
        }


class SourcesResponse(BaseModel):
    """Response model for available sources"""
    opportunity_type: str
    region: str
    available_sources: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "opportunity_type": "jobs",
                "region": "tunisia",
                "available_sources": ["bayt", "tanitjobs", "emploi_tn", "aneti", "keejob"]
            }
        }


class StatsResponse(BaseModel):
    """Response model for statistics"""
    total: int
    by_type: Dict[str, int]
    by_source: Dict[str, int]
    by_country: Optional[Dict[str, int]] = None
    scraped_at: str
