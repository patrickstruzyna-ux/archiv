from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Dialogue(db.Model):
    __tablename__ = 'dialogue'
    
    id = db.Column(db.String(255), primary_key=True)
    topic_id = db.Column(db.String(255), db.ForeignKey('topic.id'), nullable=False)
    persona_a = db.Column(db.String(255), nullable=False)
    persona_b = db.Column(db.String(255), nullable=False)
    dialogue_data = db.Column(db.Text)  # JSON string of dialogue lines
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to topic
    topic = db.relationship('Topic', backref='dialogues')
    
    def __repr__(self):
        return f'<Dialogue {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'topic_id': self.topic_id,
            'persona_a': self.persona_a,
            'persona_b': self.persona_b,
            'dialogue_data': self.dialogue_data,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class DialogueLine(db.Model):
    __tablename__ = 'dialogue_line'
    
    id = db.Column(db.Integer, primary_key=True)
    dialogue_id = db.Column(db.String(255), db.ForeignKey('dialogue.id'), nullable=False)
    speaker = db.Column(db.String(255), nullable=False)
    text = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.Float, nullable=False)
    
    # Relationship to dialogue
    dialogue = db.relationship('Dialogue', backref='lines')
    
    def __repr__(self):
        return f'<DialogueLine {self.speaker}: {self.text[:50]}...>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'dialogue_id': self.dialogue_id,
            'speaker': self.speaker,
            'text': self.text,
            'timestamp': self.timestamp
        }

