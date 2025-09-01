from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Topic(db.Model):
    __tablename__ = 'topic'
    
    id = db.Column(db.String(255), primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text)
    keywords = db.Column(db.Text)  # JSON string of keywords array
    sources = db.Column(db.Text)  # JSON string of video content IDs
    relevance_score = db.Column(db.Float, default=0.0)
    trending_score = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Topic {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'keywords': self.keywords,
            'sources': self.sources,
            'relevance_score': self.relevance_score,
            'trending_score': self.trending_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

