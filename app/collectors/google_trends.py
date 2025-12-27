from pytrends.request import TrendReq
import asyncio
from typing import List, Dict
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class GoogleTrendsCollector:
    def __init__(self):
        self.pytrends = TrendReq(hl='en-US', tz=360)
        
        # Popular n8n workflow keywords
        self.keywords = [
            "n8n slack integration",
            "n8n google sheets",
            "n8n webhook",
            "n8n email automation",
            "n8n airtable",
            "n8n notion",
            "n8n discord bot",
            "n8n zapier alternative",
            "n8n workflow automation",
            "n8n tutorial",
        ]
    
    def _calculate_trend_change(self, data) -> float:
        """Calculate percentage change in interest over last 30 days"""
        if data.empty or len(data) < 2:
            return 0.0
        
        # Compare last 7 days average to previous 23 days average
        recent = data.iloc[-7:].mean().values[0]
        previous = data.iloc[-30:-7].mean().values[0]
        
        if previous == 0:
            return 0.0
        
        change = ((recent - previous) / previous) * 100
        return round(change, 2)
    
    def get_keyword_interest(self, keyword: str, country: str = "US") -> Dict:
        """Get search interest for a keyword (synchronous method)"""
        try:
            # Build payload
            self.pytrends.build_payload(
                [keyword],
                cat=0,
                timeframe='today 3-m',  # Last 3 months
                geo=country,
                gprop=''
            )
            
            # Get interest over time
            interest_df = self.pytrends.interest_over_time()
            
            if interest_df.empty:
                return None
            
            # Calculate metrics
            avg_interest = int(interest_df[keyword].mean())
            max_interest = int(interest_df[keyword].max())
            trend_change = self._calculate_trend_change(interest_df[[keyword]])
            
            # Estimate search volume (rough approximation)
            # Google Trends shows relative popularity (0-100)
            # We'll create an estimated volume based on the interest score
            estimated_volume = avg_interest * 100  # Rough multiplier
            
            return {
                "workflow_name": keyword,
                "platform": "Google",
                "popularity_metrics": {
                    "avg_interest": avg_interest,
                    "max_interest": max_interest,
                    "trend_change_pct": trend_change,
                    "estimated_monthly_searches": estimated_volume
                },
                "source_url": f"https://trends.google.com/trends/explore?q={keyword.replace(' ', '+')}",
                "country": country,
                "category": self._extract_category(keyword)
            }
        
        except Exception as e:
            logger.error(f"Error getting trends for '{keyword}' in {country}: {e}")
            return None
    
    def _extract_category(self, keyword: str) -> str:
        """Extract category from keyword"""
        keyword_lower = keyword.lower()
        
        if any(word in keyword_lower for word in ["slack", "discord", "teams"]):
            return "Communication"
        elif any(word in keyword_lower for word in ["sheets", "airtable", "notion"]):
            return "Data Management"
        elif any(word in keyword_lower for word in ["email", "gmail"]):
            return "Email Automation"
        elif "webhook" in keyword_lower:
            return "API Integration"
        else:
            return "General Automation"
    
    async def collect_workflows(self, countries: List[str] = ["US", "IN"]) -> List[Dict]:
        """Main collection method"""
        all_workflows = []
        
        for country in countries:
            logger.info(f"Collecting Google Trends for {country}")
            
            for keyword in self.keywords:
                # Run the synchronous method in a thread pool
                workflow = await asyncio.to_thread(
                    self.get_keyword_interest, keyword, country
                )
                
                if workflow:
                    all_workflows.append(workflow)
                
                # Rate limiting - Google Trends is sensitive
                await asyncio.sleep(2)
        
        logger.info(f"Collected {len(all_workflows)} Google Trends workflows")
        return all_workflows

# Test function
async def test_google_trends_collector():
    collector = GoogleTrendsCollector()
    workflows = await collector.collect_workflows(countries=["US"])
    
    print(f"\n✅ Collected {len(workflows)} workflows")
    if workflows:
        print("\n📊 Sample workflow:")
        import json
        print(json.dumps(workflows[0], indent=2))

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(test_google_trends_collector())