from flask import Blueprint, request, jsonify
from src.models.dialogue import Dialogue, DialogueLine
from src.models.user import db
import uuid
import json

dialogues_bp = Blueprint('dialogues', __name__)

@dialogues_bp.route('/dialogues', methods=['GET'])
def get_all_dialogues():
    """Get all dialogues with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        topic_id = request.args.get('topic_id')
        
        query = Dialogue.query
        
        if topic_id:
            query = query.filter(Dialogue.topic_id == topic_id)
        
        dialogues = query.order_by(Dialogue.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'dialogues': [dialogue.to_dict() for dialogue in dialogues.items],
            'total': dialogues.total,
            'pages': dialogues.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues/<dialogue_id>', methods=['GET'])
def get_dialogue(dialogue_id):
    """Get specific dialogue by ID with its lines"""
    try:
        dialogue = Dialogue.query.get_or_404(dialogue_id)
        dialogue_dict = dialogue.to_dict()
        
        # Get dialogue lines
        lines = DialogueLine.query.filter_by(dialogue_id=dialogue_id).order_by(DialogueLine.timestamp).all()
        dialogue_dict['lines'] = [line.to_dict() for line in lines]
        
        return jsonify(dialogue_dict)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues', methods=['POST'])
def create_dialogue():
    """Create new dialogue"""
    try:
        data = request.get_json()
        
        dialogue = Dialogue(
            id=data.get('id', str(uuid.uuid4())),
            topic_id=data['topic_id'],
            persona_a=data.get('persona_a', 'Expert'),
            persona_b=data.get('persona_b', 'Learner'),
            dialogue_data=json.dumps(data.get('dialogue_data', []))
        )
        
        db.session.add(dialogue)
        db.session.commit()
        
        # Create dialogue lines if provided
        if 'lines' in data:
            for line_data in data['lines']:
                line = DialogueLine(
                    dialogue_id=dialogue.id,
                    speaker=line_data['speaker'],
                    text=line_data['text'],
                    timestamp=line_data['timestamp']
                )
                db.session.add(line)
        
        db.session.commit()
        
        return jsonify(dialogue.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues/<dialogue_id>', methods=['PUT'])
def update_dialogue(dialogue_id):
    """Update existing dialogue"""
    try:
        dialogue = Dialogue.query.get_or_404(dialogue_id)
        data = request.get_json()
        
        dialogue.topic_id = data.get('topic_id', dialogue.topic_id)
        dialogue.persona_a = data.get('persona_a', dialogue.persona_a)
        dialogue.persona_b = data.get('persona_b', dialogue.persona_b)
        
        if 'dialogue_data' in data:
            dialogue.dialogue_data = json.dumps(data['dialogue_data'])
        
        db.session.commit()
        
        return jsonify(dialogue.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues/<dialogue_id>', methods=['DELETE'])
def delete_dialogue(dialogue_id):
    """Delete dialogue and its lines"""
    try:
        dialogue = Dialogue.query.get_or_404(dialogue_id)
        
        # Delete associated lines first
        DialogueLine.query.filter_by(dialogue_id=dialogue_id).delete()
        
        # Delete dialogue
        db.session.delete(dialogue)
        db.session.commit()
        
        return jsonify({'message': 'Dialogue deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues/<dialogue_id>/lines', methods=['POST'])
def add_dialogue_line(dialogue_id):
    """Add a new line to an existing dialogue"""
    try:
        dialogue = Dialogue.query.get_or_404(dialogue_id)
        data = request.get_json()
        
        line = DialogueLine(
            dialogue_id=dialogue_id,
            speaker=data['speaker'],
            text=data['text'],
            timestamp=data['timestamp']
        )
        
        db.session.add(line)
        db.session.commit()
        
        return jsonify(line.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@dialogues_bp.route('/dialogues/<dialogue_id>/lines/<int:line_id>', methods=['DELETE'])
def delete_dialogue_line(dialogue_id, line_id):
    """Delete a specific dialogue line"""
    try:
        line = DialogueLine.query.filter_by(id=line_id, dialogue_id=dialogue_id).first_or_404()
        db.session.delete(line)
        db.session.commit()
        
        return jsonify({'message': 'Dialogue line deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

