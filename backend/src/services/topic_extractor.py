import json
import uuid
import re
from datetime import datetime, timedelta
from typing import List, Dict, Set, Tuple
from collections import Counter
from src.models.video_content import VideoContent
from src.models.topic import Topic
from src.models.user import db

class TopicExtractor:
    """Service for extracting and ranking topics from video content"""
    
    # AI and technology related keywords for filtering
    AI_TECH_KEYWORDS = {
        'ai', 'artificial intelligence', 'machine learning', 'ml', 'deep learning', 'neural network',
        'nlp', 'natural language processing', 'computer vision', 'robotics', 'automation',
        'algorithm', 'data science', 'big data', 'cloud computing', 'blockchain', 'cryptocurrency',
        'programming', 'coding', 'software', 'development', 'web development', 'mobile app',
        'python', 'javascript', 'react', 'node.js', 'api', 'database', 'framework',
        'technology', 'tech', 'innovation', 'startup', 'digital transformation',
        'iot', 'internet of things', 'cybersecurity', 'quantum computing', 'edge computing',
        'chatgpt', 'gpt', 'openai', 'anthropic', 'claude', 'llm', 'large language model',
        'transformer', 'attention', 'bert', 'generative ai', 'prompt engineering'
    }
    
    def __init__(self):
        """Initialize the topic extractor"""
        pass
    
    def extract_keywords_from_text(self, text: str) -> List[str]:
        """
        Extract keywords from text using simple NLP techniques
        
        Args:
            text: Input text to extract keywords from
            
        Returns:
            List of extracted keywords
        """
        if not text:
            return []
        
        # Convert to lowercase and remove special characters
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        
        # Split into words
        words = text.split()
        
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before', 'after',
            'above', 'below', 'between', 'among', 'this', 'that', 'these', 'those', 'i',
            'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
            'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers',
            'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves',
            'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is',
            'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having',
            'do', 'does', 'did', 'doing', 'will', 'would', 'should', 'could', 'can', 'may',
            'might', 'must', 'shall', 'video', 'today', 'new', 'latest', 'how', 'why', 'when'
        }
        
        # Filter out stop words and short words
        keywords = [word for word in words if len(word) > 2 and word not in stop_words]
        
        # Count frequency and return most common
        word_counts = Counter(keywords)
        
        # Return top keywords
        return [word for word, count in word_counts.most_common(20)]
    
    def extract_topics_from_content(self, video_contents: List[VideoContent]) -> List[Dict]:
        """
        Extract topics from a list of video content
        
        Args:
            video_contents: List of VideoContent objects
            
        Returns:
            List of topic dictionaries
        """
        topics = []
        
        # Group content by similar keywords/themes
        keyword_groups = {}
        
        for content in video_contents:
            # Combine title, description, and transcript for analysis
            full_text = f"{content.title} {content.description or ''} {content.transcript or ''}"
            
            # Extract keywords
            keywords = self.extract_keywords_from_text(full_text)
            
            # Filter for AI/tech related keywords
            relevant_keywords = [kw for kw in keywords if any(tech_kw in kw for tech_kw in self.AI_TECH_KEYWORDS)]
            
            if not relevant_keywords:
                continue
            
            # Group by primary keyword
            primary_keyword = relevant_keywords[0] if relevant_keywords else keywords[0] if keywords else "general"
            
            if primary_keyword not in keyword_groups:
                keyword_groups[primary_keyword] = {
                    'videos': [],
                    'all_keywords': [],
                    'total_relevance': 0
                }
            
            keyword_groups[primary_keyword]['videos'].append(content.id)
            keyword_groups[primary_keyword]['all_keywords'].extend(relevant_keywords)
            keyword_groups[primary_keyword]['total_relevance'] += self._calculate_content_relevance(content)
        
        # Create topics from keyword groups
        for primary_keyword, group_data in keyword_groups.items():
            if len(group_data['videos']) >= 1:  # At least 1 video to form a topic
                
                # Get most common keywords for this topic
                keyword_counts = Counter(group_data['all_keywords'])
                top_keywords = [kw for kw, count in keyword_counts.most_common(10)]
                
                topic_data = {
                    'id': str(uuid.uuid4()),
                    'title': self._generate_topic_title(primary_keyword, top_keywords),
                    'description': self._generate_topic_description(primary_keyword, top_keywords, group_data['videos']),
                    'keywords': top_keywords,
                    'sources': group_data['videos'],
                    'relevance_score': group_data['total_relevance'] / len(group_data['videos']),
                    'trending_score': self._calculate_trending_score(group_data['videos'], video_contents)
                }
                
                topics.append(topic_data)
        
        # Sort topics by combined score
        topics.sort(key=lambda x: x['relevance_score'] + x['trending_score'], reverse=True)
        
        return topics
    
    def _calculate_content_relevance(self, content: VideoContent) -> float:
        """Calculate relevance score for a piece of content"""
        score = 0.0
        
        # Base score
        score += 1.0
        
        # Recency bonus (newer content gets higher score)
        if content.publish_date:
            days_old = (datetime.utcnow() - content.publish_date).days
            if days_old <= 1:
                score += 2.0
            elif days_old <= 7:
                score += 1.0
            elif days_old <= 30:
                score += 0.5
        
        # Content quality indicators
        if content.transcript and len(content.transcript) > 1000:
            score += 1.0
        
        if content.description and len(content.description) > 100:
            score += 0.5
        
        # Channel authority (simplified)
        high_authority_channels = ['Two Minute Papers', 'DeepLearning.AI', 'Andrej Karpathy', 'OpenAI']
        if content.channel in high_authority_channels:
            score += 1.5
        
        return score
    
    def _calculate_trending_score(self, video_ids: List[str], all_contents: List[VideoContent]) -> float:
        """Calculate trending score based on video publication patterns"""
        score = 0.0
        
        # Get videos for this topic
        topic_videos = [v for v in all_contents if v.id in video_ids]
        
        if not topic_videos:
            return score
        
        # Recent publication bonus
        recent_videos = [v for v in topic_videos if v.publish_date and 
                        (datetime.utcnow() - v.publish_date).days <= 1]
        
        score += len(recent_videos) * 2.0
        
        # Multiple channels covering same topic
        unique_channels = len(set(v.channel for v in topic_videos))
        if unique_channels > 1:
            score += unique_channels * 0.5
        
        return score
    
    def _generate_topic_title(self, primary_keyword: str, keywords: List[str]) -> str:
        """Generate a human-readable topic title"""
        # Capitalize and clean up the primary keyword
        title = primary_keyword.replace('_', ' ').title()
        
        # Add context from other keywords if relevant
        if len(keywords) > 1:
            secondary = keywords[1].replace('_', ' ')
            if secondary != primary_keyword:
                title += f" and {secondary.title()}"
        
        return title
    
    def _generate_topic_description(self, primary_keyword: str, keywords: List[str], video_ids: List[str]) -> str:
        """Generate a topic description"""
        description = f"Discussion about {primary_keyword.replace('_', ' ')} "
        
        if len(keywords) > 1:
            description += f"covering aspects like {', '.join(keywords[1:4])}"
        
        description += f". Based on {len(video_ids)} recent video(s) from various AI and technology channels."
        
        return description
    
    def save_topics(self, topic_data_list: List[Dict]) -> int:
        """
        Save extracted topics to database
        
        Args:
            topic_data_list: List of topic dictionaries
            
        Returns:
            Number of topics saved
        """
        saved_count = 0
        
        for topic_data in topic_data_list:
            try:
                # Check if topic already exists (by title)
                existing = Topic.query.filter_by(title=topic_data['title']).first()
                
                if not existing:
                    topic = Topic(
                        id=topic_data['id'],
                        title=topic_data['title'],
                        description=topic_data['description'],
                        keywords=json.dumps(topic_data['keywords']),
                        sources=json.dumps(topic_data['sources']),
                        relevance_score=topic_data['relevance_score'],
                        trending_score=topic_data['trending_score']
                    )
                    
                    db.session.add(topic)
                    saved_count += 1
                else:
                    # Update existing topic with new scores and sources
                    existing.relevance_score = max(existing.relevance_score, topic_data['relevance_score'])
                    existing.trending_score = max(existing.trending_score, topic_data['trending_score'])
                    
                    # Merge sources
                    existing_sources = json.loads(existing.sources or '[]')
                    new_sources = topic_data['sources']
                    merged_sources = list(set(existing_sources + new_sources))
                    existing.sources = json.dumps(merged_sources)
                    
            except Exception as e:
                print(f"Error saving topic {topic_data['title']}: {str(e)}")
                db.session.rollback()
                continue
        
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error committing topics to database: {str(e)}")
            db.session.rollback()
            saved_count = 0
            
        return saved_count
    
    def process_recent_content(self, days_back: int = 2) -> Tuple[int, int]:
        """
        Process recent content to extract and save topics
        
        Args:
            days_back: Number of days to look back for content
            
        Returns:
            Tuple of (topics_created, topics_updated)
        """
        # Get recent content
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        recent_content = VideoContent.query.filter(
            VideoContent.scraped_at >= cutoff_date
        ).all()
        
        if not recent_content:
            return 0, 0
        
        # Extract topics
        topics = self.extract_topics_from_content(recent_content)
        
        # Save topics
        saved_count = self.save_topics(topics)
        
        return saved_count, len(topics) - saved_count

