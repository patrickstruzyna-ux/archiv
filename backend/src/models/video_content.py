from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class VideoContent(db.Model):
    __tablename__ = 'video_content'
    
    id = db.Column(db.String(255), primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text)
    transcript = db.Column(db.Text)
    channel = db.Column(db.String(255), nullable=False)
    publish_date = db.Column(db.DateTime, nullable=False)
    url = db.Column(db.String(500), nullable=False)
    tags = db.Column(db.Text)  # JSON string of tags array
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<VideoContent {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'transcript': self.transcript,
            'channel': self.channel,
            'publish_date': self.publish_date.isoformat() if self.publish_date else None,
            'url': self.url,
            'tags': self.tags,
            'scraped_at': self.scraped_at.isoformat() if self.scraped_at else None
        }

