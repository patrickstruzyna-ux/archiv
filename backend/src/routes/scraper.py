from flask import Blueprint, request, jsonify
from src.services.youtube_scraper import YouTubeScraper
from src.services.topic_extractor import TopicExtractor
import os

scraper_bp = Blueprint('scraper', __name__)

@scraper_bp.route('/scraper/channels', methods=['GET'])
def get_target_channels():
    """Get list of target YouTube channels"""
    try:
        scraper = YouTubeScraper()
        return jsonify({
            'channels': scraper.TARGET_CHANNELS,
            'total': len(scraper.TARGET_CHANNELS)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/scraper/scrape', methods=['POST'])
def scrape_content():
    """Trigger content scraping from YouTube channels"""
    try:
        data = request.get_json() or {}
        days_back = data.get('days_back', 2)
        api_key = data.get('api_key') or os.getenv('YOUTUBE_API_KEY')
        
        scraper = YouTubeScraper(api_key=api_key)
        
        # Scrape content
        video_contents = scraper.scrape_all_channels(days_back=days_back)
        
        # Save to database
        saved_count = scraper.save_scraped_content(video_contents)
        
        return jsonify({
            'message': 'Content scraping completed',
            'videos_found': len(video_contents),
            'videos_saved': saved_count,
            'days_back': days_back
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/scraper/extract-topics', methods=['POST'])
def extract_topics():
    """Extract topics from scraped content"""
    try:
        data = request.get_json() or {}
        days_back = data.get('days_back', 2)
        
        extractor = TopicExtractor()
        
        # Process recent content and extract topics
        topics_created, topics_updated = extractor.process_recent_content(days_back=days_back)
        
        return jsonify({
            'message': 'Topic extraction completed',
            'topics_created': topics_created,
            'topics_updated': topics_updated,
            'days_back': days_back
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/scraper/full-pipeline', methods=['POST'])
def run_full_pipeline():
    """Run the complete scraping and topic extraction pipeline"""
    try:
        data = request.get_json() or {}
        days_back = data.get('days_back', 2)
        api_key = data.get('api_key') or os.getenv('YOUTUBE_API_KEY')
        
        # Step 1: Scrape content
        scraper = YouTubeScraper(api_key=api_key)
        video_contents = scraper.scrape_all_channels(days_back=days_back)
        videos_saved = scraper.save_scraped_content(video_contents)
        
        # Step 2: Extract topics
        extractor = TopicExtractor()
        topics_created, topics_updated = extractor.process_recent_content(days_back=days_back)
        
        return jsonify({
            'message': 'Full pipeline completed successfully',
            'scraping': {
                'videos_found': len(video_contents),
                'videos_saved': videos_saved
            },
            'topic_extraction': {
                'topics_created': topics_created,
                'topics_updated': topics_updated
            },
            'days_back': days_back
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/scraper/status', methods=['GET'])
def get_scraper_status():
    """Get current status of the scraper"""
    try:
        from src.models.video_content import VideoContent
        from src.models.topic import Topic
        from datetime import datetime, timedelta
        
        # Get recent statistics
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        recent_videos = VideoContent.query.filter(
            VideoContent.scraped_at >= cutoff_date
        ).count()
        
        recent_topics = Topic.query.filter(
            Topic.created_at >= cutoff_date
        ).count()
        
        total_videos = VideoContent.query.count()
        total_topics = Topic.query.count()
        
        return jsonify({
            'status': 'operational',
            'statistics': {
                'total_videos': total_videos,
                'total_topics': total_topics,
                'recent_videos_7d': recent_videos,
                'recent_topics_7d': recent_topics
            },
            'target_channels': len(YouTubeScraper.TARGET_CHANNELS)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

