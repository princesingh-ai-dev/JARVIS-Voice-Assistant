"""
News Service - Get top headlines using free news APIs
"""
import requests
from typing import List, Dict
from core.command_parser import CommandResult
import config


class NewsService:
    """Get news headlines using free news APIs."""
    
    # NewsAPI endpoints
    NEWSAPI_URL = "https://newsapi.org/v2/top-headlines"
    
    # Backup free API (GNews)
    GNEWS_URL = "https://gnews.io/api/v4/top-headlines"
    
    def __init__(self, api_key: str = None):
        """
        Initialize news service.
        
        Args:
            api_key: NewsAPI key (free tier)
        """
        self.api_key = api_key or config.NEWS_API_KEY
    
    def get_news(self, params: str = "", full_text: str = "") -> CommandResult:
        """
        Get top news headlines.
        
        Args:
            params: Optional category (tech, sports, business, etc.)
            full_text: Full command text
            
        Returns:
            CommandResult with news headlines
        """
        category = self._extract_category(params, full_text)
        
        if self.api_key:
            return self._get_newsapi_headlines(category)
        else:
            # Fallback to scraping top headlines
            return self._get_fallback_news()
    
    def _get_newsapi_headlines(self, category: str = None) -> CommandResult:
        """Get headlines from NewsAPI."""
        try:
            params = {
                "apiKey": self.api_key,
                "country": "in",  # India
                "pageSize": 5
            }
            
            if category:
                params["category"] = category
            
            response = requests.get(
                self.NEWSAPI_URL,
                params=params,
                timeout=10
            )
            
            if response.status_code == 401:
                return CommandResult(
                    success=False,
                    response="Invalid news API key. Please check your NewsAPI key."
                )
            
            response.raise_for_status()
            data = response.json()
            
            articles = data.get("articles", [])
            
            if not articles:
                return CommandResult(
                    success=False,
                    response="No news articles found."
                )
            
            # Format headlines
            headlines = []
            for i, article in enumerate(articles[:5], 1):
                title = article.get("title", "No title")
                # Clean up title (remove source suffix like " - CNN")
                if " - " in title:
                    title = title.rsplit(" - ", 1)[0]
                headlines.append(f"{i}. {title}")
            
            category_text = f" in {category}" if category else ""
            news_text = f"Here are the top headlines{category_text}: " + " ... ".join(headlines)
            
            return CommandResult(
                success=True,
                response=news_text,
                data=articles
            )
            
        except requests.exceptions.RequestException as e:
            return CommandResult(
                success=False,
                response=f"Could not fetch news: {str(e)}"
            )
    
    def _get_fallback_news(self) -> CommandResult:
        """Get news without API key using web scraping."""
        try:
            from bs4 import BeautifulSoup
            
            # Use Google News RSS
            rss_url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
            
            response = requests.get(rss_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'xml')
            items = soup.find_all('item', limit=5)
            
            headlines = []
            for i, item in enumerate(items, 1):
                title = item.find('title')
                if title:
                    headlines.append(f"{i}. {title.text}")
            
            if not headlines:
                return CommandResult(
                    success=False,
                    response="Could not fetch news headlines at this time."
                )
            
            news_text = "Here are the top headlines: " + " ... ".join(headlines)
            
            return CommandResult(
                success=True,
                response=news_text
            )
            
        except Exception as e:
            return CommandResult(
                success=False,
                response="News service is not configured. Please add your NewsAPI key to the .env file, or check your internet connection."
            )
    
    def _extract_category(self, params: str, full_text: str) -> str:
        """Extract news category from command."""
        text = (params + " " + full_text).lower()
        
        categories = {
            "technology": ["tech", "technology", "gadgets", "software"],
            "sports": ["sports", "cricket", "football", "game"],
            "business": ["business", "finance", "market", "economy"],
            "entertainment": ["entertainment", "movies", "bollywood", "celebrity"],
            "health": ["health", "medical", "covid", "wellness"],
            "science": ["science", "research", "discovery"],
        }
        
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        
        return None  # General news


# Quick test
if __name__ == "__main__":
    news = NewsService()
    result = news.get_news()
    print(result.response)
