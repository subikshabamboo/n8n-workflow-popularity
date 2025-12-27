import asyncio
import logging
from app.databases.database import async_session_maker, init_db
from app.databases import crud
from app.collectors.youtube import YouTubeCollector
from app.collectors.discourse import DiscourseCollector
from app.collectors.google_trends import GoogleTrendsCollector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def calculate_composite_score(workflow: dict) -> float:
    """
    Calculate a composite popularity score
    Normalizes different metrics to a 0-100 scale
    """
    platform = workflow["platform"]
    metrics = workflow["popularity_metrics"]
    
    score = 0.0
    
    if platform == "YouTube":
        # YouTube scoring (weighted)
        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        comments = metrics.get("comments", 0)
        
        # Normalize and weight
        view_score = min(views / 10000, 100) * 0.5  # Views (50% weight)
        engagement_score = min((likes + comments * 5) / 500, 100) * 0.5  # Engagement (50% weight)
        score = view_score + engagement_score
        
    elif platform == "Forum":
        # Forum scoring
        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        replies = metrics.get("replies", 0)
        
        view_score = min(views / 1000, 100) * 0.4
        engagement_score = min((likes * 2 + replies * 5) / 100, 100) * 0.6
        score = view_score + engagement_score
        
    elif platform == "Google":
        # Google Trends scoring
        avg_interest = metrics.get("avg_interest", 0)
        trend_change = metrics.get("trend_change_pct", 0)
        
        interest_score = avg_interest * 0.7  # 70% weight on current interest
        trend_score = max(min(trend_change, 50), 0) * 0.3  # 30% weight on trend
        score = interest_score + trend_score
    
    return round(min(score, 100), 2)

async def collect_and_populate():
    """Collect data from all sources and populate database"""
    
    logger.info("="*60)
    logger.info("Starting data collection...")
    logger.info("="*60)
    
    # Initialize database
    await init_db()
    
    # Collect from all sources
    youtube_collector = YouTubeCollector()
    forum_collector = DiscourseCollector()
    trends_collector = GoogleTrendsCollector()
    
    logger.info("\n📺 Collecting YouTube workflows...")
    youtube_workflows = await youtube_collector.collect_workflows(countries=["US", "IN"])
    logger.info(f"✅ Collected {len(youtube_workflows)} YouTube workflows")
    
    logger.info("\n💬 Collecting Forum workflows...")
    forum_workflows = await forum_collector.collect_workflows()
    logger.info(f"✅ Collected {len(forum_workflows)} Forum workflows")
    
    logger.info("\n🔍 Collecting Google Trends workflows...")
    trends_workflows = await trends_collector.collect_workflows(countries=["US", "IN"])
    logger.info(f"✅ Collected {len(trends_workflows)} Google Trends workflows")
    
    # Combine all workflows
    all_workflows = youtube_workflows + forum_workflows + trends_workflows
    
    logger.info(f"\n📊 Total workflows collected: {len(all_workflows)}")
    
    # Calculate composite scores
    logger.info("Calculating composite scores...")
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
    
    # Insert into database
    logger.info("Inserting into database...")
    async with async_session_maker() as session:
        # Clear existing data
        await crud.delete_all_workflows(session)
        logger.info("Cleared old data")
        
        # Insert new data
        count = await crud.bulk_create_workflows(session, db_workflows)
        logger.info(f"✅ Inserted {count} workflows into database")
    
    logger.info("="*60)
    logger.info("Data collection and population complete!")
    logger.info("="*60)
    
    # Show summary
    platforms = {}
    countries = {}
    for w in all_workflows:
        platforms[w["platform"]] = platforms.get(w["platform"], 0) + 1
        countries[w["country"]] = countries.get(w["country"], 0) + 1
    
    logger.info("\n📈 Summary:")
    logger.info(f"  Total: {len(all_workflows)} workflows")
    logger.info(f"  By Platform: {platforms}")
    logger.info(f"  By Country: {countries}")

if __name__ == "__main__":
    asyncio.run(collect_and_populate())