from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import asyncio
import logging
from datetime import datetime
from app.databases.database import async_session_maker, init_db
from app.databases import crud
from app.collectors.youtube import YouTubeCollector
from app.collectors.discourse import DiscourseCollector
from app.collectors.google_trends import GoogleTrendsCollector

logger = logging.getLogger(__name__)

def calculate_composite_score(workflow: dict) -> float:
    """Calculate a composite popularity score"""
    platform = workflow["platform"]
    metrics = workflow["popularity_metrics"]
    
    score = 0.0
    
    if platform == "YouTube":
        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        comments = metrics.get("comments", 0)
        
        view_score = min(views / 10000, 100) * 0.5
        engagement_score = min((likes + comments * 5) / 500, 100) * 0.5
        score = view_score + engagement_score
        
    elif platform == "Forum":
        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        replies = metrics.get("replies", 0)
        
        view_score = min(views / 1000, 100) * 0.4
        engagement_score = min((likes * 2 + replies * 5) / 100, 100) * 0.6
        score = view_score + engagement_score
        
    elif platform == "Google":
        avg_interest = metrics.get("avg_interest", 0)
        trend_change = metrics.get("trend_change_pct", 0)
        
        interest_score = avg_interest * 0.7
        trend_score = max(min(trend_change, 50), 0) * 0.3
        score = interest_score + trend_score
    
    return round(min(score, 100), 2)

async def collect_and_update_workflows():
    """Scheduled job to collect and update workflow data"""
    try:
        logger.info("="*60)
        logger.info(f"Starting scheduled workflow collection at {datetime.now()}")
        logger.info("="*60)
        
        # Initialize collectors
        youtube_collector = YouTubeCollector()
        forum_collector = DiscourseCollector()
        trends_collector = GoogleTrendsCollector()
        
        # Collect from all sources
        logger.info("Collecting YouTube workflows...")
        youtube_workflows = await youtube_collector.collect_workflows(countries=["US", "IN"])
        
        logger.info("Collecting Forum workflows...")
        forum_workflows = await forum_collector.collect_workflows()
        
        logger.info("Collecting Google Trends workflows...")
        trends_workflows = await trends_collector.collect_workflows(countries=["US", "IN"])
        
        # Combine all workflows
        all_workflows = youtube_workflows + forum_workflows + trends_workflows
        logger.info(f"Total workflows collected: {len(all_workflows)}")
        
        # Calculate composite scores
        for workflow in all_workflows:
            workflow["composite_score"] = calculate_composite_score(workflow)
        
        # Prepare for database insertion
        db_workflows = []
        for workflow in all_workflows:
            db_workflows.append({
                "workflow_name": workflow["workflow_name"],
                "platform": workflow["platform"],
                "country": workflow["country"],
                "popularity_metrics": workflow["popularity_metrics"],
                "source_url": workflow.get("source_url"),
                "category": workflow.get("category"),
                "composite_score": workflow.get("composite_score")
            })
        
        # Update database
        async with async_session_maker() as session:
            # Clear old data
            await crud.delete_all_workflows(session)
            logger.info("Cleared old workflow data")
            
            # Insert new data
            count = await crud.bulk_create_workflows(session, db_workflows)
            logger.info(f"✅ Updated database with {count} workflows")
        
        logger.info("="*60)
        logger.info(f"Scheduled collection completed successfully at {datetime.now()}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Error in scheduled collection: {e}", exc_info=True)

def start_scheduler():
    """Start the APScheduler for automated data collection"""
    scheduler = AsyncIOScheduler()
    
    # Schedule daily collection at 2 AM
    scheduler.add_job(
        collect_and_update_workflows,
        trigger=CronTrigger(hour=2, minute=0),
        id="daily_workflow_collection",
        name="Daily Workflow Data Collection",
        replace_existing=True
    )
    
    # Optional: Weekly deep collection on Sundays at 3 AM
    # scheduler.add_job(
    #     collect_and_update_workflows,
    #     trigger=CronTrigger(day_of_week='sun', hour=3, minute=0),
    #     id="weekly_workflow_collection",
    #     name="Weekly Deep Workflow Collection",
    #     replace_existing=True
    # )
    
    scheduler.start()
    logger.info("Scheduler started successfully")
    logger.info("Next collection: Daily at 2:00 AM")
    
    return scheduler

# For testing: run collection immediately
async def run_collection_now():
    """Run collection immediately (for testing)"""
    await init_db()
    await collect_and_update_workflows()

if __name__ == "__main__":
    # Test the collection job
    asyncio.run(run_collection_now())