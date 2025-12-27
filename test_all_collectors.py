import asyncio
import logging
from app.collectors.youtube import YouTubeCollector
from app.collectors.discourse import DiscourseCollector
from app.collectors.google_trends import GoogleTrendsCollector

logging.basicConfig(level=logging.INFO)

async def test_all():
    print("\n" + "="*60)
    print("🚀 TESTING ALL DATA COLLECTORS")
    print("="*60)
    
    # Test YouTube
    print("\n📺 Testing YouTube Collector...")
    yt_collector = YouTubeCollector()
    yt_workflows = await yt_collector.collect_workflows(countries=["US"])
    print(f"✅ YouTube: Collected {len(yt_workflows)} workflows")
    
    # Test Forum
    print("\n💬 Testing Forum Collector...")
    forum_collector = DiscourseCollector()
    forum_workflows = await forum_collector.collect_workflows()
    print(f"✅ Forum: Collected {len(forum_workflows)} workflows")
    
    # Test Google Trends
    print("\n🔍 Testing Google Trends Collector...")
    trends_collector = GoogleTrendsCollector()
    trends_workflows = await trends_collector.collect_workflows(countries=["US"])
    print(f"✅ Google Trends: Collected {len(trends_workflows)} workflows")
    
    # Summary
    total = len(yt_workflows) + len(forum_workflows) + len(trends_workflows)
    print("\n" + "="*60)
    print(f"🎉 TOTAL WORKFLOWS COLLECTED: {total}")
    print("="*60)
    print(f"  📺 YouTube: {len(yt_workflows)}")
    print(f"  💬 Forum: {len(forum_workflows)}")
    print(f"  🔍 Google: {len(trends_workflows)}")
    print("="*60)
    
    if total >= 50:
        print("\n✅ SUCCESS! You have 50+ workflows (requirement met)")
    else:
        print(f"\n⚠️  Need {50 - total} more workflows to meet requirement")

if __name__ == "__main__":
    asyncio.run(test_all())