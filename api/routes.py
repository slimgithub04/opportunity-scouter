"""
API routes for scraping service
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime

from .models import (
    ScrapeRequest, FilterRequest, OpportunityResponse,
    SourcesResponse, StatsResponse, OpportunityType, Region
)
from .config import SCRAPER_REGISTRY, DEFAULT_MAX_RESULTS, MAX_RESULTS_LIMIT, SOURCES_INFO
from .scraper_factory import ScraperFactory
from modules.opportunities_aggregator import OpportunitiesAggregator
from modules.utils import get_stats

router = APIRouter()


@router.get("/", tags=["Info"])
async def root():
    """API root endpoint"""
    return {
        "message": "Opportunity Scout API",
        "version": "1.0.0",
        "endpoints": {
            "scrape": "/api/scrape",
            "sources": "/api/sources",
            "health": "/api/health"
        }
    }


@router.get("/health", tags=["Info"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/sources", response_model=SourcesResponse, tags=["Discovery"])
async def get_available_sources(
    opportunity_type: OpportunityType = Query(..., description="Type of opportunity"),
    region: str = Query("all", description="Region to check")
):
    """
    Get available sources for a given opportunity type and region
    
    Example: /api/sources?opportunity_type=jobs&region=tunisia
    """
    opp_type = opportunity_type.value
    
    if opp_type not in SCRAPER_REGISTRY:
        raise HTTPException(status_code=400, detail=f"Unknown opportunity type: {opp_type}")
    
    region_sources = SCRAPER_REGISTRY[opp_type]
    
    # For non-job types, default to global if region not found
    if opp_type != 'jobs' and region not in region_sources:
        region = 'global' if 'global' in region_sources else 'all'
    
    # Get sources for specific region or all
    if region in region_sources:
        sources = region_sources[region]
    elif region in ['all', 'global']:
        # Combine all unique sources
        sources = list(set([s for sources_list in region_sources.values() for s in sources_list]))
    else:
        # If region not found, return empty list
        sources = []
    
    return SourcesResponse(
        opportunity_type=opp_type,
        region=region,
        available_sources=sources
    )


@router.post("/scrape", response_model=OpportunityResponse, tags=["Scraping"])
async def scrape_opportunities(request: ScrapeRequest):
    """
    Scrape opportunities based on type, region, and sources
    
    Example request body:
    ```json
    {
        "opportunity_type": "jobs",
        "region": "tunisia",
        "sources": ["bayt", "tanitjobs"],
        "keyword": "developer",
        "max_results": 20
    }
    ```
    """
    opp_type = request.opportunity_type.value
    region = request.region or "all"
    keyword = request.keyword or "developer"
    max_results = min(request.max_results or DEFAULT_MAX_RESULTS, MAX_RESULTS_LIMIT)
    
    # Get available sources for this type and region
    if opp_type not in SCRAPER_REGISTRY:
        raise HTTPException(status_code=400, detail=f"Unknown opportunity type: {opp_type}")
    
    region_sources = SCRAPER_REGISTRY[opp_type]
    
    # Determine which sources to use
    if request.sources:
        sources_to_scrape = request.sources
    elif region in region_sources:
        sources_to_scrape = region_sources[region]
    elif region in ['all', 'global']:
        sources_to_scrape = list(set([s for sources_list in region_sources.values() for s in sources_list]))
    else:
        raise HTTPException(status_code=400, detail=f"No sources available for region: {region}")
    
    # Scrape from each source
    all_opportunities = []
    sources_used = []
    errors = []
    
    for source in sources_to_scrape:
        try:
            if opp_type == 'jobs':
                results = ScraperFactory.scrape_jobs(source, region, keyword, max_results)
            elif opp_type == 'hackathons':
                results = ScraperFactory.scrape_hackathons(source, keyword, max_results)
            elif opp_type == 'competitions':
                results = ScraperFactory.scrape_competitions(source, keyword, max_results)
            elif opp_type == 'opensource':
                results = ScraperFactory.scrape_opensource(source, keyword, max_results)
            elif opp_type == 'events':
                results = ScraperFactory.scrape_events(source, keyword, max_results)
            else:
                continue
            
            all_opportunities.extend(results)
            sources_used.append(source)
            
        except Exception as e:
            errors.append({"source": source, "error": str(e)})
            continue
    
    # Prepare response
    metadata = {
        "opportunity_type": opp_type,
        "region": region,
        "keyword": keyword,
        "sources_requested": sources_to_scrape,
        "sources_used": sources_used,
        "sources_failed": [e["source"] for e in errors],
        "scraped_at": datetime.now().isoformat()
    }
    
    if errors:
        metadata["errors"] = errors
    
    return OpportunityResponse(
        success=len(all_opportunities) > 0,
        count=len(all_opportunities),
        opportunities=all_opportunities,
        metadata=metadata
    )


@router.post("/scrape/filter", response_model=OpportunityResponse, tags=["Scraping"])
async def scrape_and_filter(
    scrape_request: ScrapeRequest,
    filter_request: FilterRequest
):
    """
    Scrape opportunities and apply filters
    
    Combines scraping with filtering by skills, location, experience level
    """
    # First scrape
    scrape_response = await scrape_opportunities(scrape_request)
    
    if not scrape_response.success:
        return scrape_response
    
    # Apply filters
    aggregator = OpportunitiesAggregator()
    
    if scrape_request.opportunity_type.value == 'jobs':
        aggregator.add_jobs(scrape_response.opportunities)
    elif scrape_request.opportunity_type.value == 'hackathons':
        aggregator.add_hackathons(scrape_response.opportunities)
    elif scrape_request.opportunity_type.value == 'competitions':
        aggregator.add_competitions(scrape_response.opportunities)
    elif scrape_request.opportunity_type.value == 'opensource':
        aggregator.add_opensource(scrape_response.opportunities)
    elif scrape_request.opportunity_type.value == 'events':
        aggregator.add_events(scrape_response.opportunities)
    
    filtered = aggregator.get_all()
    
    # Apply skill filter
    if filter_request.skills:
        filtered = aggregator.filter_by_skills(filter_request.skills)
    
    # Apply location filter
    if filter_request.locations:
        filtered = aggregator.filter_by_location(filter_request.locations)
    
    # Apply entry-level filter
    if filter_request.entry_level_only:
        filtered = aggregator.filter_entry_level()
    
    scrape_response.opportunities = filtered
    scrape_response.count = len(filtered)
    scrape_response.metadata["filters_applied"] = {
        "skills": filter_request.skills,
        "locations": filter_request.locations,
        "entry_level_only": filter_request.entry_level_only
    }
    
    return scrape_response


@router.get("/stats", response_model=StatsResponse, tags=["Analytics"])
async def get_scraping_stats(
    opportunity_type: Optional[OpportunityType] = Query(None, description="Filter by opportunity type")
):
    """
    Get statistics about available opportunities
    
    Note: This endpoint would typically query a database of previously scraped data
    """
    # This is a placeholder - in production, you'd query your database
    return StatsResponse(
        total=0,
        by_type={},
        by_source={},
        scraped_at=datetime.now().isoformat()
    )


@router.get("/sources/info", tags=["Discovery"])
async def get_sources_info(
    source: Optional[str] = Query(None, description="Get info for specific source")
):
    """
    Get detailed information about all sources or a specific source
    
    Returns comprehensive details including:
    - Description and purpose
    - Strengths and best use cases
    - Regional coverage
    - Official website
    
    Example: /api/sources/info?source=bayt
    """
    if source:
        if source in SOURCES_INFO:
            return {
                "source": source,
                "info": SOURCES_INFO[source]
            }
        else:
            raise HTTPException(status_code=404, detail=f"Source '{source}' not found")
    
    # Return all sources info
    return {
        "total_sources": len(SOURCES_INFO),
        "sources": SOURCES_INFO
    }
