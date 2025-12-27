from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.databases.database import get_db
from app.databases import crud
from app.api.models import WorkflowResponse, WorkflowListResponse, StatsResponse, HealthResponse
from app.databases.models import Workflow
from collections import Counter
from datetime import datetime

router = APIRouter()

def workflow_to_response(workflow: Workflow) -> dict:
    """Convert DB model to API response format"""
    return {
        "workflow": workflow.workflow_name,
        "platform": workflow.platform,
        "popularity_metrics": workflow.popularity_metrics,
        "country": workflow.country,
        "source_url": workflow.source_url,
        "category": workflow.category,
        "composite_score": workflow.composite_score,
        "collected_at": workflow.collected_at
    }

@router.get("/workflows", response_model=WorkflowListResponse)
async def get_workflows(
    platform: Optional[str] = Query(None, description="Filter by platform: YouTube, Forum, or Google (case-insensitive)"),
    country: Optional[str] = Query(None, description="Filter by country: US, IN, or Global (case-insensitive)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: Optional[int] = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get workflows with optional filters
    
    - **platform**: Filter by platform (YouTube, Forum, Google) - case-insensitive
    - **country**: Filter by country (US, IN, Global) - case-insensitive
    - **category**: Filter by category
    - **limit**: Maximum number of results (default: 100, max: 1000)
    - **offset**: Pagination offset (default: 0)
    """
    # Normalize case for filters
    if platform:
        platform = platform.capitalize()  # youtube -> Youtube -> YouTube
        if platform.lower() == "youtube":
            platform = "YouTube"
    if country:
        country = country.upper()  # us -> US
    
    workflows = await crud.get_workflows(
        db=db,
        platform=platform,
        country=country,
        category=category,
        limit=limit,
        offset=offset
    )
    
    total = await crud.get_workflow_count(
        db=db,
        platform=platform,
        country=country
    )
    
    return {
        "total": total,
        "count": len(workflows),
        "offset": offset,
        "limit": limit,
        "workflows": [workflow_to_response(w) for w in workflows]
    }

@router.get("/workflows/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow_by_id(
    workflow_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific workflow by ID"""
    workflow = await crud.get_workflow_by_id(db, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return workflow_to_response(workflow)

@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """
    Get statistics about collected workflows
    
    Returns counts by platform, country, and category
    """
    workflows = await crud.get_workflows(db=db)
    
    platforms = Counter(w.platform for w in workflows)
    countries = Counter(w.country for w in workflows)
    categories = Counter(w.category for w in workflows if w.category)
    
    last_updated = max((w.collected_at for w in workflows), default=None)
    
    return {
        "total_workflows": len(workflows),
        "by_platform": dict(platforms),
        "by_country": dict(countries),
        "by_category": dict(categories),
        "last_updated": last_updated
    }

@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Health check endpoint
    
    Returns API status and database connectivity
    """
    try:
        workflows = await crud.get_workflows(db=db, limit=1)
        total = await crud.get_workflow_count(db=db)
        last_collection = workflows[0].collected_at if workflows else None
        
        return {
            "status": "healthy",
            "version": "1.0.0",
            "database_connected": True,
            "total_workflows": total,
            "last_collection": last_collection
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "version": "1.0.0",
            "database_connected": False,
            "total_workflows": 0,
            "last_collection": None
        }