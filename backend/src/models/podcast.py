from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Podcast(db.Model):
    __tablename__ = 'podcast'
    
    id = db.Column(db.String(255), primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text)
    dialogue_id = db.Column(db.String(255), db.ForeignKey('dialogue.id'), nullable=False)
    audio_file_path = db.Column(db.String(500))
    duration = db.Column(db.Float)  # Duration in seconds
    status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    published_at = db.Column(db.DateTime)
    
    # Relationship to dialogue
    dialogue = db.relationship('Dialogue', backref='podcasts')
    
    def __repr__(self):
        return f'<Podcast {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'dialogue_id': self.dialogue_id,
            'audio_file_path': self.audio_file_path,
            'duration': self.duration,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'published_at': self.published_at.isoformat() if self.published_at else None
        }

