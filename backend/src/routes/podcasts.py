from flask import Blueprint, request, jsonify, send_file
from src.models.podcast import Podcast
from src.models.user import db
import uuid
import os

podcasts_bp = Blueprint('podcasts', __name__)

@podcasts_bp.route('/podcasts', methods=['GET'])
def get_all_podcasts():
    """Get all podcasts with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        
        query = Podcast.query
        
        if status:
            query = query.filter(Podcast.status == status)
        
        podcasts = query.order_by(Podcast.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'podcasts': [podcast.to_dict() for podcast in podcasts.items],
            'total': podcasts.total,
            'pages': podcasts.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts/<podcast_id>', methods=['GET'])
def get_podcast(podcast_id):
    """Get specific podcast by ID"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        return jsonify(podcast.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts', methods=['POST'])
def create_podcast():
    """Create new podcast"""
    try:
        data = request.get_json()
        
        podcast = Podcast(
            id=data.get('id', str(uuid.uuid4())),
            title=data['title'],
            description=data.get('description'),
            dialogue_id=data['dialogue_id'],
            audio_file_path=data.get('audio_file_path'),
            duration=data.get('duration'),
            status=data.get('status', 'pending')
        )
        
        db.session.add(podcast)
        db.session.commit()
        
        return jsonify(podcast.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts/<podcast_id>', methods=['PUT'])
def update_podcast(podcast_id):
    """Update existing podcast"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        data = request.get_json()
        
        podcast.title = data.get('title', podcast.title)
        podcast.description = data.get('description', podcast.description)
        podcast.audio_file_path = data.get('audio_file_path', podcast.audio_file_path)
        podcast.duration = data.get('duration', podcast.duration)
        podcast.status = data.get('status', podcast.status)
        
        if data.get('status') == 'completed' and not podcast.published_at:
            from datetime import datetime
            podcast.published_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify(podcast.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts/<podcast_id>', methods=['DELETE'])
def delete_podcast(podcast_id):
    """Delete podcast"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        
        # Delete audio file if it exists
        if podcast.audio_file_path and os.path.exists(podcast.audio_file_path):
            os.remove(podcast.audio_file_path)
        
        db.session.delete(podcast)
        db.session.commit()
        
        return jsonify({'message': 'Podcast deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts/<podcast_id>/audio', methods=['GET'])
def get_podcast_audio(podcast_id):
    """Download podcast audio file"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        
        if not podcast.audio_file_path or not os.path.exists(podcast.audio_file_path):
            return jsonify({'error': 'Audio file not found'}), 404
        
        return send_file(
            podcast.audio_file_path,
            as_attachment=True,
            download_name=f"{podcast.title}.wav"
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@podcasts_bp.route('/podcasts/recent', methods=['GET'])
def get_recent_podcasts():
    """Get recent completed podcasts"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        podcasts = Podcast.query.filter_by(status='completed').order_by(
            Podcast.published_at.desc()
        ).limit(limit).all()
        
        return jsonify({
            'podcasts': [podcast.to_dict() for podcast in podcasts]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

