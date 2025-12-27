import httpx
import asyncio
from typing import List, Dict
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

class YouTubeCollector:
    def __init__(self):
        self.api_key = settings.youtube_api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"
        
        # High-value search queries for n8n workflows
        self.search_queries = [
            "n8n workflow tutorial",
            "n8n automation",
            "n8n slack integration",
            "n8n google sheets",
            "n8n webhook",
            "n8n email automation",
            "n8n airtable",
            "n8n notion automation",
            "n8n discord bot",
            "n8n whatsapp automation",
            "n8n zapier alternative",
            "n8n workflow examples",
        ]
    
    async def search_videos(self, query: str, region_code: str = "US", max_results: int = 10) -> List[str]:
        """Search for videos and return video IDs"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/search",
                    params={
                        "part": "id",
                        "q": query,
                        "type": "video",
                        "regionCode": region_code,
                        "maxResults": max_results,
                        "key": self.api_key,
                        "relevanceLanguage": "en",
                        "order": "viewCount"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                video_ids = [item["id"]["videoId"] for item in data.get("items", [])]
                return video_ids
            
            except Exception as e:
                logger.error(f"Error searching YouTube for '{query}': {e}")
                return []
    
    async def get_video_details(self, video_ids: List[str]) -> List[Dict]:
        """Get detailed statistics for videos"""
        if not video_ids:
            return []
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/videos",
                    params={
                        "part": "snippet,statistics",
                        "id": ",".join(video_ids),
                        "key": self.api_key
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                videos = []
                for item in data.get("items", []):
                    snippet = item.get("snippet", {})
                    stats = item.get("statistics", {})
                    
                    views = int(stats.get("viewCount", 0))
                    likes = int(stats.get("likeCount", 0))
                    comments = int(stats.get("commentCount", 0))
                    
                    # Calculate engagement ratios
                    like_ratio = round(likes / views, 4) if views > 0 else 0
                    comment_ratio = round(comments / views, 4) if views > 0 else 0
                    
                    videos.append({
                        "workflow_name": snippet.get("title", ""),
                        "platform": "YouTube",
                        "popularity_metrics": {
                            "views": views,
                            "likes": likes,
                            "comments": comments,
                            "like_to_view_ratio": like_ratio,
                            "comment_to_view_ratio": comment_ratio
                        },
                        "source_url": f"https://www.youtube.com/watch?v={item['id']}",
                        "category": self._extract_category(snippet.get("title", ""))
                    })
                
                return videos
            
            except Exception as e:
                logger.error(f"Error getting video details: {e}")
                return []
    
    def _extract_category(self, title: str) -> str:
        """Simple category extraction based on keywords"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ["slack", "discord", "teams"]):
            return "Communication"
        elif any(word in title_lower for word in ["sheets", "excel", "airtable", "notion"]):
            return "Data Management"
        elif any(word in title_lower for word in ["email", "gmail", "outlook"]):
            return "Email Automation"
        elif any(word in title_lower for word in ["whatsapp", "sms", "telegram"]):
            return "Messaging"
        elif any(word in title_lower for word in ["webhook", "api", "http"]):
            return "API Integration"
        else:
            return "General Automation"
    
    async def collect_workflows(self, countries: List[str] = ["US", "IN"]) -> List[Dict]:
        """Main collection method"""
        all_workflows = []
        
        for country in countries:
            logger.info(f"Collecting YouTube workflows for {country}")
            
            for query in self.search_queries:
                # Search for videos
                video_ids = await self.search_videos(query, region_code=country, max_results=5)
                
                if video_ids:
                    # Get details
                    videos = await self.get_video_details(video_ids)
                    
                    # Add country info
                    for video in videos:
                        video["country"] = country
                    
                    all_workflows.extend(videos)
                
                # Rate limiting - be nice to the API
                await asyncio.sleep(0.5)
        
        logger.info(f"Collected {len(all_workflows)} YouTube workflows")
        return all_workflows

# Test function
async def test_youtube_collector():
    collector = YouTubeCollector()
    workflows = await collector.collect_workflows(countries=["US"])
    
    print(f"\n✅ Collected {len(workflows)} workflows")
    if workflows:
        print("\n📊 Sample workflow:")
        import json
        print(json.dumps(workflows[0], indent=2))

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    asyncio.run(test_youtube_collector())