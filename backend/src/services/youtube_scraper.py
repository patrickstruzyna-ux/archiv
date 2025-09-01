import requests
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from src.models.video_content import VideoContent
from src.models.user import db

class YouTubeScraper:
    """Service for scraping YouTube content from specified channels"""
    
    # List of target YouTube channels as specified in the design document
    TARGET_CHANNELS = [
        "AI Explained",
        "Skill Leap AI", 
        "The AI Grid",
        "ByCloud AI",
        "In the World of AI",
        "Two Minute Papers",
        "Sam Witteveen AI",
        "Matt Wolfe",
        "The AI Advantage",
        "All About AI",
        "freeCodeCamp.org",
        "Traversy Media",
        "The Net Ninja",
        "Programming with Mosh",
        "Corey Schafer",
        "Fireship",
        "Web Dev Simplified",
        "The Coding Train",
        "Tech with Tim",
        "Academind",
        "DeepLearning.AI",
        "Yannic Kilcher",
        "StatQuest with Josh Starmer",
        "Andrej Karpathy"
    ]
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the YouTube scraper with optional API key"""
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"
        
    def search_channel_videos(self, channel_name: str, days_back: int = 2) -> List[Dict]:
        """
        Search for recent videos from a specific channel
        
        Args:
            channel_name: Name of the YouTube channel
            days_back: Number of days to look back for videos
            
        Returns:
            List of video data dictionaries
        """
        videos = []
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)
        
        try:
            if self.api_key:
                # Use YouTube Data API if API key is available
                videos = self._search_with_api(channel_name, start_date, end_date)
            else:
                # Use alternative scraping method (RSS feeds, web scraping, etc.)
                videos = self._search_with_rss(channel_name, start_date, end_date)
                
        except Exception as e:
            print(f"Error scraping channel {channel_name}: {str(e)}")
            
        return videos
    
    def _search_with_api(self, channel_name: str, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Search using YouTube Data API"""
        videos = []
        
        try:
            # First, get channel ID
            search_url = f"{self.base_url}/search"
            search_params = {
                'part': 'snippet',
                'q': channel_name,
                'type': 'channel',
                'key': self.api_key,
                'maxResults': 1
            }
            
            response = requests.get(search_url, params=search_params)
            response.raise_for_status()
            search_data = response.json()
            
            if not search_data.get('items'):
                return videos
                
            channel_id = search_data['items'][0]['snippet']['channelId']
            
            # Get recent videos from the channel
            videos_url = f"{self.base_url}/search"
            videos_params = {
                'part': 'snippet',
                'channelId': channel_id,
                'type': 'video',
                'order': 'date',
                'publishedAfter': start_date.isoformat() + 'Z',
                'publishedBefore': end_date.isoformat() + 'Z',
                'key': self.api_key,
                'maxResults': 50
            }
            
            response = requests.get(videos_url, params=videos_params)
            response.raise_for_status()
            videos_data = response.json()
            
            for item in videos_data.get('items', []):
                video_data = {
                    'id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'],
                    'channel': channel_name,
                    'publish_date': datetime.fromisoformat(item['snippet']['publishedAt'].replace('Z', '+00:00')),
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                    'tags': item['snippet'].get('tags', []),
                    'transcript': None  # Will be fetched separately
                }
                videos.append(video_data)
                
        except Exception as e:
            print(f"API search error for {channel_name}: {str(e)}")
            
        return videos
    
    def _search_with_rss(self, channel_name: str, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Search using RSS feeds or web scraping as fallback"""
        videos = []
        
        # This is a simplified implementation
        # In a real scenario, you would implement RSS feed parsing or web scraping
        print(f"RSS/Web scraping not implemented for {channel_name}")
        
        return videos
    
    def get_video_transcript(self, video_id: str) -> Optional[str]:
        """
        Get transcript for a specific video
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Video transcript text or None if not available
        """
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            
            # Try to get transcript
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            
            # Combine all transcript segments
            transcript_text = ' '.join([item['text'] for item in transcript_list])
            
            return transcript_text
            
        except Exception as e:
            print(f"Error fetching transcript for {video_id}: {str(e)}")
            return None
    
    def scrape_all_channels(self, days_back: int = 2) -> List[VideoContent]:
        """
        Scrape all target channels for recent content
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of VideoContent objects
        """
        all_videos = []
        
        for channel in self.TARGET_CHANNELS:
            print(f"Scraping channel: {channel}")
            
            videos = self.search_channel_videos(channel, days_back)
            
            for video_data in videos:
                # Get transcript
                transcript = self.get_video_transcript(video_data['id'])
                video_data['transcript'] = transcript
                
                # Create VideoContent object
                video_content = VideoContent(
                    id=video_data['id'],
                    title=video_data['title'],
                    description=video_data['description'],
                    transcript=video_data['transcript'],
                    channel=video_data['channel'],
                    publish_date=video_data['publish_date'],
                    url=video_data['url'],
                    tags=json.dumps(video_data['tags'])
                )
                
                all_videos.append(video_content)
        
        return all_videos
    
    def save_scraped_content(self, video_contents: List[VideoContent]) -> int:
        """
        Save scraped content to database
        
        Args:
            video_contents: List of VideoContent objects to save
            
        Returns:
            Number of videos saved
        """
        saved_count = 0
        
        for video_content in video_contents:
            try:
                # Check if video already exists
                existing = VideoContent.query.get(video_content.id)
                if not existing:
                    db.session.add(video_content)
                    saved_count += 1
                else:
                    # Update existing content
                    existing.transcript = video_content.transcript
                    existing.scraped_at = datetime.utcnow()
                    
            except Exception as e:
                print(f"Error saving video {video_content.id}: {str(e)}")
                db.session.rollback()
                continue
        
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error committing to database: {str(e)}")
            db.session.rollback()
            saved_count = 0
            
        return saved_count

