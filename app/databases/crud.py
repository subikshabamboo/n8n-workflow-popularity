from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.databases.models import Workflow
from typing import List, Optional
from datetime import datetime

async def create_workflow(db: AsyncSession, workflow_data: dict) -> Workflow:
    """Create a new workflow entry"""
    workflow = Workflow(**workflow_data)
    db.add(workflow)
    await db.commit()
    await db.refresh(workflow)
    return workflow

async def bulk_create_workflows(db: AsyncSession, workflows_data: List[dict]) -> int:
    """Bulk insert workflows"""
    workflows = [Workflow(**data) for data in workflows_data]
    db.add_all(workflows)
    await db.commit()
    return len(workflows)

async def get_workflows(
    db: AsyncSession,
    platform: Optional[str] = None,
    country: Optional[str] = None,
    category: Optional[str] = None,
    limit: Optional[int] = None,
    offset: int = 0
) -> List[Workflow]:
    """Get workflows with optional filters"""
    query = select(Workflow)
    
    if platform:
        query = query.where(Workflow.platform == platform)
    if country:
        query = query.where(Workflow.country == country)
    if category:
        query = query.where(Workflow.category == category)
    
    # Order by composite_score (highest first) or collected_at (newest first)
    query = query.order_by(Workflow.composite_score.desc().nullslast(), Workflow.collected_at.desc())
    
    if limit:
        query = query.limit(limit)
    if offset:
        query = query.offset(offset)
    
    result = await db.execute(query)
    return result.scalars().all()

async def get_workflow_count(
    db: AsyncSession,
    platform: Optional[str] = None,
    country: Optional[str] = None
) -> int:
    """Get total count of workflows"""
    query = select(Workflow)
    
    if platform:
        query = query.where(Workflow.platform == platform)
    if country:
        query = query.where(Workflow.country == country)
    
    result = await db.execute(query)
    return len(result.scalars().all())

async def delete_all_workflows(db: AsyncSession) -> int:
    """Delete all workflows (useful for refresh)"""
    result = await db.execute(delete(Workflow))
    await db.commit()
    return result.rowcount

async def get_workflow_by_id(db: AsyncSession, workflow_id: int) -> Optional[Workflow]:
    """Get a single workflow by ID"""
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    return result.scalar_one_or_none()