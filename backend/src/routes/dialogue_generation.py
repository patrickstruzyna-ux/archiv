from flask import Blueprint, request, jsonify
from src.services.dialogue_generator import DialogueGenerator
from src.models.topic import Topic
from src.models.dialogue import Dialogue
import os

dialogue_generation_bp = Blueprint('dialogue_generation', __name__)

@dialogue_generation_bp.route('/generate/dialogue', methods=['POST'])
def generate_dialogue():
    """Generate dialogue for a specific topic"""
    try:
        data = request.get_json()
        topic_id = data.get('topic_id')
        target_duration = data.get('target_duration', 20)  # Default 20 minutes
        api_key = data.get('api_key') or os.getenv('OPENAI_API_KEY')
        
        if not topic_id:
            return jsonify({'error': 'topic_id is required'}), 400
        
        # Check if topic exists
        topic = Topic.query.get(topic_id)
        if not topic:
            return jsonify({'error': 'Topic not found'}), 404
        
        # Generate dialogue
        generator = DialogueGenerator(api_key=api_key)
        dialogue_id = generator.generate_dialogue_for_topic(topic_id, target_duration)
        
        if dialogue_id:
            return jsonify({
                'message': 'Dialogue generated successfully',
                'dialogue_id': dialogue_id,
                'topic_id': topic_id,
                'target_duration': target_duration
            })
        else:
            return jsonify({'error': 'Failed to generate dialogue'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogue_generation_bp.route('/generate/dialogue/batch', methods=['POST'])
def generate_batch_dialogues():
    """Generate dialogues for multiple top topics"""
    try:
        data = request.get_json() or {}
        limit = data.get('limit', 5)  # Generate for top 5 topics by default
        target_duration = data.get('target_duration', 20)
        api_key = data.get('api_key') or os.getenv('OPENAI_API_KEY')
        
        # Get top topics
        top_topics = Topic.query.order_by(
            (Topic.relevance_score + Topic.trending_score).desc()
        ).limit(limit).all()
        
        if not top_topics:
            return jsonify({'error': 'No topics found'}), 404
        
        generator = DialogueGenerator(api_key=api_key)
        results = []
        
        for topic in top_topics:
            # Check if dialogue already exists for this topic
            existing_dialogue = Dialogue.query.filter_by(topic_id=topic.id).first()
            
            if existing_dialogue:
                results.append({
                    'topic_id': topic.id,
                    'topic_title': topic.title,
                    'status': 'already_exists',
                    'dialogue_id': existing_dialogue.id
                })
                continue
            
            # Generate new dialogue
            dialogue_id = generator.generate_dialogue_for_topic(topic.id, target_duration)
            
            if dialogue_id:
                results.append({
                    'topic_id': topic.id,
                    'topic_title': topic.title,
                    'status': 'generated',
                    'dialogue_id': dialogue_id
                })
            else:
                results.append({
                    'topic_id': topic.id,
                    'topic_title': topic.title,
                    'status': 'failed',
                    'dialogue_id': None
                })
        
        successful = len([r for r in results if r['status'] in ['generated', 'already_exists']])
        
        return jsonify({
            'message': f'Batch dialogue generation completed',
            'total_topics': len(top_topics),
            'successful': successful,
            'results': results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogue_generation_bp.route('/generate/dialogue/auto', methods=['POST'])
def auto_generate_daily_dialogue():
    """Automatically generate dialogue for the best topic of the day"""
    try:
        data = request.get_json() or {}
        target_duration = data.get('target_duration', 20)
        api_key = data.get('api_key') or os.getenv('OPENAI_API_KEY')
        
        # Get the top topic that doesn't have a dialogue yet
        from datetime import datetime, timedelta
        
        # Look for topics from the last 24 hours
        cutoff_date = datetime.utcnow() - timedelta(days=1)
        
        top_topic = Topic.query.filter(
            Topic.created_at >= cutoff_date
        ).outerjoin(Dialogue).filter(
            Dialogue.id.is_(None)  # No existing dialogue
        ).order_by(
            (Topic.relevance_score + Topic.trending_score).desc()
        ).first()
        
        if not top_topic:
            return jsonify({'error': 'No suitable topic found for dialogue generation'}), 404
        
        # Generate dialogue
        generator = DialogueGenerator(api_key=api_key)
        dialogue_id = generator.generate_dialogue_for_topic(top_topic.id, target_duration)
        
        if dialogue_id:
            return jsonify({
                'message': 'Daily dialogue generated successfully',
                'dialogue_id': dialogue_id,
                'topic_id': top_topic.id,
                'topic_title': top_topic.title,
                'relevance_score': top_topic.relevance_score,
                'trending_score': top_topic.trending_score
            })
        else:
            return jsonify({'error': 'Failed to generate daily dialogue'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogue_generation_bp.route('/generate/personas', methods=['GET'])
def get_personas():
    """Get information about the dialogue personas"""
    try:
        generator = DialogueGenerator()
        
        return jsonify({
            'persona_a': generator.persona_a,
            'persona_b': generator.persona_b
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogue_generation_bp.route('/generate/dialogue/<dialogue_id>/preview', methods=['GET'])
def preview_dialogue(dialogue_id):
    """Get a preview of generated dialogue"""
    try:
        dialogue = Dialogue.query.get_or_404(dialogue_id)
        
        # Get first few lines for preview
        from src.models.dialogue import DialogueLine
        preview_lines = DialogueLine.query.filter_by(
            dialogue_id=dialogue_id
        ).order_by(DialogueLine.timestamp).limit(10).all()
        
        return jsonify({
            'dialogue_id': dialogue_id,
            'topic_id': dialogue.topic_id,
            'persona_a': dialogue.persona_a,
            'persona_b': dialogue.persona_b,
            'preview_lines': [line.to_dict() for line in preview_lines],
            'total_lines': len(dialogue.lines),
            'created_at': dialogue.created_at.isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

