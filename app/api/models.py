from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime

class WorkflowResponse(BaseModel):
    """Response model matching the assignment specification"""
    workflow: str
    platform: str
    popularity_metrics: Dict[str, Any]
    country: str
    source_url: Optional[str] = None
    category: Optional[str] = None
    composite_score: Optional[float] = None
    collected_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class WorkflowListResponse(BaseModel):
    """Response for list endpoints with metadata"""
    total: int
    count: int
    offset: int
    limit: Optional[int]
    workflows: List[WorkflowResponse]

class StatsResponse(BaseModel):
    """Statistics about collected workflows"""
    total_workflows: int
    by_platform: Dict[str, int]
    by_country: Dict[str, int]
    by_category: Dict[str, int]
    last_updated: Optional[datetime]

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    database_connected: bool
    total_workflows: int
    last_collection: Optional[datetime]