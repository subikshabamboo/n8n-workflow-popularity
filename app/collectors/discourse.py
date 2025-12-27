import httpx
import asyncio
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class DiscourseCollector:
    def __init__(self):
        self.base_url = "https://community.n8n.io"
        self.headers = {
            "User-Agent": "n8n-workflow-tracker/1.0"
        }
    
    async def get_top_topics(self, period: str = "all", per_page: int = 50) -> List[Dict]:
        """Get top topics from the forum"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/top.json",
                    params={
                        "period": period,
                        "per_page": per_page
                    },
                    headers=self.headers,
                    timeout=15.0
                )
                response.raise_for_status()
                data = response.json()
                
                return data.get("topic_list", {}).get("topics", [])
            
            except Exception as e:
                logger.error(f"Error fetching forum topics: {e}")
                return []
    
    async def get_topic_details(self, topic_id: int) -> Dict:
        """Get detailed information about a specific topic"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/t/{topic_id}.json",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
            
            except Exception as e:
                logger.error(f"Error fetching topic {topic_id}: {e}")
                return {}
    
    def _is_workflow_related(self, title: str) -> bool:
        """Check if topic is workflow-related"""
        workflow_keywords = [
            "workflow", "automation", "integrate", "connect",
            "webhook", "trigger", "tutorial", "example",
            "use case", "scenario", "template", "setup",
            "guide", "how to"
        ]
        title_lower = title.lower()
        return any(keyword in title_lower for keyword in workflow_keywords)
    
    def _extract_category(self, title: str) -> str:
        """Extract workflow category from title"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ["slack", "discord", "teams", "telegram"]):
            return "Communication"
        elif any(word in title_lower for word in ["sheets", "excel", "airtable", "notion", "database"]):
            return "Data Management"
        elif any(word in title_lower for word in ["email", "gmail", "outlook", "mail"]):
            return "Email Automation"
        elif any(word in title_lower for word in ["whatsapp", "sms", "message"]):
            return "Messaging"
        elif any(word in title_lower for word in ["shopify", "woocommerce", "ecommerce"]):
            return "E-commerce"
        elif any(word in title_lower for word in ["webhook", "api", "http"]):
            return "API Integration"
        else:
            return "General Automation"
    
    async def collect_workflows(self) -> List[Dict]:
        """Main collection method"""
        all_workflows = []
        
        logger.info("Collecting forum workflows")
        
        # Get top topics
        topics = await self.get_top_topics(period="all", per_page=100)
        
        workflow_topics = [
            topic for topic in topics 
            if self._is_workflow_related(topic.get("title", ""))
        ]
        
        logger.info(f"Found {len(workflow_topics)} workflow-related topics")
        
        # Get details for top workflow topics (limit to avoid too many requests)
        for topic in workflow_topics[:30]:  # Limit to top 30
            topic_id = topic.get("id")
            views = topic.get("views", 0)
            likes = topic.get("like_count", 0)
            replies = topic.get("posts_count", 1) - 1  # Subtract original post
            
            # Get unique contributor count
            details = await self.get_topic_details(topic_id)
            contributors = len(set(
                post.get("username") 
                for post in details.get("post_stream", {}).get("posts", [])
            )) if details else 1
            
            workflow = {
                "workflow_name": topic.get("title", ""),
                "platform": "Forum",
                "popularity_metrics": {
                    "views": views,
                    "likes": likes,
                    "replies": replies,
                    "contributors": contributors
                },
                "source_url": f"{self.base_url}/t/{topic_id}",
                "country": "Global",  # Forum is global
                "category": self._extract_category(topic.get("title", ""))
            }
            
            all_workflows.append(workflow)
            
            # Rate limiting
            await asyncio.sleep(0.3)
        
        logger.info(f"Collected {len(all_workflows)} forum workflows")
        return all_workflows

# Test function
async def test_discourse_collector():
    collector = DiscourseCollector()
    workflows = await collector.collect_workflows()
    
    print(f"\n✅ Collected {len(workflows)} workflows")
    if workflows:
        print("\n📊 Sample workflow:")
        import json
        print(json.dumps(workflows[0], indent=2))

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(test_discourse_collector())