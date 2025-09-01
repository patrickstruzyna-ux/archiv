from flask import Blueprint, request, jsonify
from src.models.topic import Topic
from src.models.user import db
import uuid
import json

topics_bp = Blueprint('topics', __name__)

@topics_bp.route('/topics', methods=['GET'])
def get_all_topics():
    """Get all topics with optional filtering and sorting"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        sort_by = request.args.get('sort_by', 'created_at')  # created_at, relevance_score, trending_score
        order = request.args.get('order', 'desc')  # asc, desc
        
        query = Topic.query
        
        # Apply sorting
        if sort_by == 'relevance_score':
            if order == 'asc':
                query = query.order_by(Topic.relevance_score.asc())
            else:
                query = query.order_by(Topic.relevance_score.desc())
        elif sort_by == 'trending_score':
            if order == 'asc':
                query = query.order_by(Topic.trending_score.asc())
            else:
                query = query.order_by(Topic.trending_score.desc())
        else:  # created_at
            if order == 'asc':
                query = query.order_by(Topic.created_at.asc())
            else:
                query = query.order_by(Topic.created_at.desc())
        
        topics = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'topics': [topic.to_dict() for topic in topics.items],
            'total': topics.total,
            'pages': topics.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@topics_bp.route('/topics/<topic_id>', methods=['GET'])
def get_topic(topic_id):
    """Get specific topic by ID"""
    try:
        topic = Topic.query.get_or_404(topic_id)
        return jsonify(topic.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@topics_bp.route('/topics', methods=['POST'])
def create_topic():
    """Create new topic"""
    try:
        data = request.get_json()
        
        topic = Topic(
            id=data.get('id', str(uuid.uuid4())),
            title=data['title'],
            description=data.get('description'),
            keywords=json.dumps(data.get('keywords', [])),
            sources=json.dumps(data.get('sources', [])),
            relevance_score=data.get('relevance_score', 0.0),
            trending_score=data.get('trending_score', 0.0)
        )
        
        db.session.add(topic)
        db.session.commit()
        
        return jsonify(topic.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topics_bp.route('/topics/<topic_id>', methods=['PUT'])
def update_topic(topic_id):
    """Update existing topic"""
    try:
        topic = Topic.query.get_or_404(topic_id)
        data = request.get_json()
        
        topic.title = data.get('title', topic.title)
        topic.description = data.get('description', topic.description)
        topic.relevance_score = data.get('relevance_score', topic.relevance_score)
        topic.trending_score = data.get('trending_score', topic.trending_score)
        
        if 'keywords' in data:
            topic.keywords = json.dumps(data['keywords'])
        if 'sources' in data:
            topic.sources = json.dumps(data['sources'])
        
        db.session.commit()
        
        return jsonify(topic.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topics_bp.route('/topics/<topic_id>', methods=['DELETE'])
def delete_topic(topic_id):
    """Delete topic"""
    try:
        topic = Topic.query.get_or_404(topic_id)
        db.session.delete(topic)
        db.session.commit()
        
        return jsonify({'message': 'Topic deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topics_bp.route('/topics/top', methods=['GET'])
def get_top_topics():
    """Get top topics based on combined relevance and trending scores"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        # Calculate combined score and get top topics
        topics = Topic.query.order_by(
            (Topic.relevance_score + Topic.trending_score).desc()
        ).limit(limit).all()
        
        return jsonify({
            'topics': [topic.to_dict() for topic in topics]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

