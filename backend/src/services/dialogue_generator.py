import json
import uuid
import openai
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from src.models.topic import Topic
from src.models.dialogue import Dialogue, DialogueLine
from src.models.video_content import VideoContent
from src.models.user import db

class DialogueGenerator:
    """Service for generating conversational dialogue between AI personas"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the dialogue generator with OpenAI API key"""
        if api_key:
            openai.api_key = api_key
        
        # Define persona characteristics
        self.persona_a = {
            'name': 'Alex',
            'role': 'AI Expert',
            'characteristics': [
                'Knowledgeable about AI/tech topics',
                'Provides detailed explanations',
                'Shares industry insights',
                'Uses technical terminology appropriately',
                'Enthusiastic about new developments'
            ]
        }
        
        self.persona_b = {
            'name': 'Sam',
            'role': 'Curious Learner',
            'characteristics': [
                'Curious about new developments',
                'Asks clarifying questions',
                'Relates topics to practical applications',
                'Helps make complex topics accessible',
                'Represents the audience perspective'
            ]
        }
    
    def generate_dialogue_for_topic(self, topic_id: str, target_duration: int = 20) -> Optional[str]:
        """
        Generate a complete dialogue for a given topic
        
        Args:
            topic_id: ID of the topic to generate dialogue for
            target_duration: Target duration in minutes
            
        Returns:
            Dialogue ID if successful, None otherwise
        """
        try:
            # Get topic and related content
            topic = Topic.query.get(topic_id)
            if not topic:
                raise ValueError(f"Topic {topic_id} not found")
            
            # Get source videos for context
            source_ids = json.loads(topic.sources or '[]')
            source_videos = VideoContent.query.filter(VideoContent.id.in_(source_ids)).all()
            
            # Generate dialogue structure
            dialogue_structure = self._create_dialogue_structure(topic, source_videos, target_duration)
            
            # Generate actual dialogue content
            dialogue_lines = self._generate_dialogue_content(dialogue_structure)
            
            # Save dialogue to database
            dialogue_id = self._save_dialogue(topic_id, dialogue_lines)
            
            return dialogue_id
            
        except Exception as e:
            print(f"Error generating dialogue for topic {topic_id}: {str(e)}")
            return None
    
    def _create_dialogue_structure(self, topic: Topic, source_videos: List[VideoContent], target_duration: int) -> Dict:
        """Create the overall structure for the dialogue"""
        
        # Estimate words per minute (average speaking pace)
        words_per_minute = 150
        target_words = target_duration * words_per_minute
        
        # Define dialogue sections with approximate word allocations
        structure = {
            'introduction': {
                'duration_minutes': 2,
                'target_words': int(target_words * 0.1),
                'content': {
                    'topic_introduction': topic.title,
                    'context': topic.description,
                    'why_important': self._extract_importance(topic, source_videos)
                }
            },
            'main_discussion': {
                'duration_minutes': target_duration - 5,  # Most of the time
                'target_words': int(target_words * 0.75),
                'content': {
                    'technical_aspects': self._extract_technical_details(topic, source_videos),
                    'real_world_applications': self._extract_applications(topic, source_videos),
                    'current_developments': self._extract_recent_developments(source_videos),
                    'challenges_limitations': self._extract_challenges(topic, source_videos)
                }
            },
            'future_outlook': {
                'duration_minutes': 2,
                'target_words': int(target_words * 0.1),
                'content': {
                    'emerging_trends': self._extract_trends(topic, source_videos),
                    'potential_impacts': self._extract_impacts(topic, source_videos),
                    'what_to_watch': self._extract_watch_points(topic, source_videos)
                }
            },
            'conclusion': {
                'duration_minutes': 1,
                'target_words': int(target_words * 0.05),
                'content': {
                    'key_takeaways': self._extract_key_points(topic, source_videos),
                    'call_to_action': 'Stay curious and keep learning about AI developments'
                }
            }
        }
        
        return structure
    
    def _generate_dialogue_content(self, structure: Dict) -> List[Dict]:
        """Generate the actual dialogue content using OpenAI"""
        dialogue_lines = []
        current_timestamp = 0.0
        
        for section_name, section_data in structure.items():
            section_lines = self._generate_section_dialogue(
                section_name, 
                section_data, 
                current_timestamp
            )
            dialogue_lines.extend(section_lines)
            
            # Update timestamp
            if section_lines:
                current_timestamp = section_lines[-1]['timestamp'] + 5.0  # 5 second pause between sections
        
        return dialogue_lines
    
    def _generate_section_dialogue(self, section_name: str, section_data: Dict, start_timestamp: float) -> List[Dict]:
        """Generate dialogue for a specific section"""
        
        # Create prompt for OpenAI
        prompt = self._create_section_prompt(section_name, section_data)
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=section_data.get('target_words', 500) * 2,  # Allow for formatting
                temperature=0.7
            )
            
            # Parse the response into dialogue lines
            dialogue_text = response.choices[0].message.content
            lines = self._parse_dialogue_response(dialogue_text, start_timestamp)
            
            return lines
            
        except Exception as e:
            print(f"Error generating dialogue for section {section_name}: {str(e)}")
            return []
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for dialogue generation"""
        return f"""You are a dialogue generator for an AI podcast. Create natural, engaging conversations between two personas:

{self.persona_a['name']} ({self.persona_a['role']}): {', '.join(self.persona_a['characteristics'])}

{self.persona_b['name']} ({self.persona_b['role']}): {', '.join(self.persona_b['characteristics'])}

Guidelines:
- Create natural, conversational dialogue
- {self.persona_b['name']} should ask questions and seek clarification
- {self.persona_a['name']} should provide detailed, informative responses
- Include natural transitions and reactions
- Make complex topics accessible
- Keep the tone engaging and educational

Format your response as:
{self.persona_a['name']}: [dialogue text]
{self.persona_b['name']}: [dialogue text]
{self.persona_a['name']}: [dialogue text]
...
"""
    
    def _create_section_prompt(self, section_name: str, section_data: Dict) -> str:
        """Create a specific prompt for a dialogue section"""
        content = section_data.get('content', {})
        target_words = section_data.get('target_words', 200)
        
        prompt = f"Create a {section_name.replace('_', ' ')} dialogue section (approximately {target_words} words) covering:\n\n"
        
        for key, value in content.items():
            if value:
                prompt += f"- {key.replace('_', ' ').title()}: {value}\n"
        
        prompt += f"\nMake this section engaging and informative, with {self.persona_b['name']} asking relevant questions and {self.persona_a['name']} providing detailed explanations."
        
        return prompt
    
    def _parse_dialogue_response(self, dialogue_text: str, start_timestamp: float) -> List[Dict]:
        """Parse OpenAI response into structured dialogue lines"""
        lines = []
        current_timestamp = start_timestamp
        
        # Split by lines and parse speaker/text
        text_lines = dialogue_text.strip().split('\n')
        
        for line in text_lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for speaker pattern: "Name: text"
            if ':' in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    speaker = parts[0].strip()
                    text = parts[1].strip()
                    
                    # Validate speaker names
                    if speaker in [self.persona_a['name'], self.persona_b['name']]:
                        lines.append({
                            'speaker': speaker,
                            'text': text,
                            'timestamp': current_timestamp
                        })
                        
                        # Estimate speaking time (150 words per minute)
                        word_count = len(text.split())
                        speaking_time = (word_count / 150) * 60  # Convert to seconds
                        current_timestamp += speaking_time + 1.0  # Add 1 second pause
        
        return lines
    
    def _save_dialogue(self, topic_id: str, dialogue_lines: List[Dict]) -> str:
        """Save generated dialogue to database"""
        try:
            dialogue_id = str(uuid.uuid4())
            
            # Create dialogue record
            dialogue = Dialogue(
                id=dialogue_id,
                topic_id=topic_id,
                persona_a=self.persona_a['name'],
                persona_b=self.persona_b['name'],
                dialogue_data=json.dumps(dialogue_lines)
            )
            
            db.session.add(dialogue)
            
            # Create dialogue lines
            for line_data in dialogue_lines:
                line = DialogueLine(
                    dialogue_id=dialogue_id,
                    speaker=line_data['speaker'],
                    text=line_data['text'],
                    timestamp=line_data['timestamp']
                )
                db.session.add(line)
            
            db.session.commit()
            return dialogue_id
            
        except Exception as e:
            print(f"Error saving dialogue: {str(e)}")
            db.session.rollback()
            raise
    
    # Helper methods for extracting content from topics and videos
    def _extract_importance(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract why this topic is important"""
        keywords = json.loads(topic.keywords or '[]')
        return f"This topic is trending with keywords like {', '.join(keywords[:3])} appearing in {len(videos)} recent videos."
    
    def _extract_technical_details(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract technical aspects from video content"""
        # Simplified extraction - in practice, would use more sophisticated NLP
        technical_terms = []
        for video in videos[:3]:  # Limit to first 3 videos
            if video.transcript:
                # Look for technical terms (simplified)
                words = video.transcript.lower().split()
                tech_words = [w for w in words if any(kw in w for kw in ['algorithm', 'model', 'neural', 'training', 'data'])]
                technical_terms.extend(tech_words[:5])
        
        return f"Technical aspects include: {', '.join(set(technical_terms[:10]))}"
    
    def _extract_applications(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract real-world applications"""
        return f"Applications mentioned in recent videos include various use cases in {topic.title.lower()} technology."
    
    def _extract_recent_developments(self, videos: List[VideoContent]) -> str:
        """Extract recent developments from video content"""
        recent_titles = [v.title for v in videos[:3]]
        return f"Recent developments covered in: {'; '.join(recent_titles)}"
    
    def _extract_challenges(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract challenges and limitations"""
        return f"Current challenges in {topic.title.lower()} include technical and ethical considerations discussed in recent content."
    
    def _extract_trends(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract emerging trends"""
        return f"Emerging trends in {topic.title.lower()} based on recent video analysis."
    
    def _extract_impacts(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract potential impacts"""
        return f"Potential impacts of {topic.title.lower()} on various industries and society."
    
    def _extract_watch_points(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract what to watch for"""
        return f"Key developments to watch in {topic.title.lower()} space."
    
    def _extract_key_points(self, topic: Topic, videos: List[VideoContent]) -> str:
        """Extract key takeaways"""
        return f"Key points about {topic.title}: importance, applications, and future potential."

