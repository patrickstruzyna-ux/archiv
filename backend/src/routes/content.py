from flask import Blueprint, request, jsonify
from src.models.video_content import VideoContent
from src.models.user import db
import uuid
import json

content_bp = Blueprint('content', __name__)

@content_bp.route('/content', methods=['GET'])
def get_all_content():
    """Get all video content with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        channel = request.args.get('channel')
        
        query = VideoContent.query
        
        if channel:
            query = query.filter(VideoContent.channel == channel)
        
        content = query.order_by(VideoContent.scraped_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'content': [item.to_dict() for item in content.items],
            'total': content.total,
            'pages': content.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_bp.route('/content/<content_id>', methods=['GET'])
def get_content(content_id):
    """Get specific video content by ID"""
    try:
        content = VideoContent.query.get_or_404(content_id)
        return jsonify(content.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_bp.route('/content', methods=['POST'])
def create_content():
    """Create new video content"""
    try:
        data = request.get_json()
        
        content = VideoContent(
            id=data.get('id', str(uuid.uuid4())),
            title=data['title'],
            description=data.get('description'),
            transcript=data.get('transcript'),
            channel=data['channel'],
            publish_date=data['publish_date'],
            url=data['url'],
            tags=json.dumps(data.get('tags', []))
        )
        
        db.session.add(content)
        db.session.commit()
        
        return jsonify(content.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@content_bp.route('/content/<content_id>', methods=['PUT'])
def update_content(content_id):
    """Update existing video content"""
    try:
        content = VideoContent.query.get_or_404(content_id)
        data = request.get_json()
        
        content.title = data.get('title', content.title)
        content.description = data.get('description', content.description)
        content.transcript = data.get('transcript', content.transcript)
        content.channel = data.get('channel', content.channel)
        content.url = data.get('url', content.url)
        
        if 'tags' in data:
            content.tags = json.dumps(data['tags'])
        
        db.session.commit()
        
        return jsonify(content.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@content_bp.route('/content/<content_id>', methods=['DELETE'])
def delete_content(content_id):
    """Delete video content"""
    try:
        content = VideoContent.query.get_or_404(content_id)
        db.session.delete(content)
        db.session.commit()
        
        return jsonify({'message': 'Content deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@content_bp.route('/content/channels', methods=['GET'])
def get_channels():
    """Get list of all channels"""
    try:
        channels = db.session.query(VideoContent.channel).distinct().all()
        channel_list = [channel[0] for channel in channels]
        return jsonify({'channels': channel_list})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

