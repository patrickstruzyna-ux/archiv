import os
import uuid
import json
import subprocess
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from src.models.dialogue import Dialogue, DialogueLine
from src.models.podcast import Podcast
from src.models.user import db

class AudioSynthesizer:
    """Service for converting dialogue text to speech and creating podcast audio"""
    
    def __init__(self, audio_output_dir: str = None):
        """Initialize the audio synthesizer"""
        self.audio_output_dir = audio_output_dir or "/tmp/podcast_audio"
        self.ensure_output_directory()
        
        # Voice configurations for personas
        self.voice_configs = {
            'Alex': {
                'voice_id': 'male_voice',
                'speed': 1.0,
                'pitch': 0.0,
                'volume': 1.0
            },
            'Sam': {
                'voice_id': 'female_voice', 
                'speed': 1.0,
                'pitch': 0.2,
                'volume': 1.0
            }
        }
    
    def ensure_output_directory(self):
        """Ensure the audio output directory exists"""
        os.makedirs(self.audio_output_dir, exist_ok=True)
    
    def synthesize_dialogue_to_audio(self, dialogue_id: str) -> Optional[str]:
        """
        Convert a dialogue to audio podcast
        
        Args:
            dialogue_id: ID of the dialogue to convert
            
        Returns:
            Path to the generated audio file, or None if failed
        """
        try:
            # Get dialogue and its lines
            dialogue = Dialogue.query.get(dialogue_id)
            if not dialogue:
                raise ValueError(f"Dialogue {dialogue_id} not found")
            
            dialogue_lines = DialogueLine.query.filter_by(
                dialogue_id=dialogue_id
            ).order_by(DialogueLine.timestamp).all()
            
            if not dialogue_lines:
                raise ValueError(f"No dialogue lines found for dialogue {dialogue_id}")
            
            # Generate audio for each line
            audio_segments = []
            total_duration = 0.0
            
            for line in dialogue_lines:
                audio_path = self._synthesize_line_to_audio(line)
                if audio_path:
                    duration = self._get_audio_duration(audio_path)
                    audio_segments.append({
                        'path': audio_path,
                        'duration': duration,
                        'speaker': line.speaker,
                        'text': line.text
                    })
                    total_duration += duration
            
            # Combine audio segments into final podcast
            final_audio_path = self._combine_audio_segments(audio_segments, dialogue_id)
            
            # Clean up temporary files
            self._cleanup_temp_files(audio_segments)
            
            # Update or create podcast record
            podcast_id = self._save_podcast_record(dialogue_id, final_audio_path, total_duration)
            
            return final_audio_path
            
        except Exception as e:
            print(f"Error synthesizing dialogue {dialogue_id} to audio: {str(e)}")
            return None
    
    def _synthesize_line_to_audio(self, line: DialogueLine) -> Optional[str]:
        """
        Synthesize a single dialogue line to audio
        
        Args:
            line: DialogueLine object
            
        Returns:
            Path to the generated audio file
        """
        try:
            # Get voice configuration for speaker
            voice_config = self.voice_configs.get(line.speaker, self.voice_configs['Alex'])
            
            # Generate unique filename
            audio_filename = f"line_{line.id}_{uuid.uuid4().hex[:8]}.wav"
            audio_path = os.path.join(self.audio_output_dir, audio_filename)
            
            # Use the media_generate_speech function from the environment
            # This is a simplified approach - in production you'd use Coqui XTTS-v2
            success = self._generate_speech_simple(
                text=line.text,
                voice=voice_config['voice_id'],
                output_path=audio_path
            )
            
            if success:
                return audio_path
            else:
                return None
                
        except Exception as e:
            print(f"Error synthesizing line {line.id}: {str(e)}")
            return None
    
    def _generate_speech_simple(self, text: str, voice: str, output_path: str) -> bool:
        """
        Generate speech using a simple TTS approach
        
        Args:
            text: Text to convert to speech
            voice: Voice identifier
            output_path: Output file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # For this implementation, we'll use the media_generate_speech tool
            # In a real implementation, you would integrate with Coqui XTTS-v2
            
            # Create a simple audio file using system TTS or placeholder
            # This is a placeholder implementation
            
            # Use espeak if available (common on Linux systems)
            if self._check_espeak_available():
                return self._generate_with_espeak(text, voice, output_path)
            else:
                # Create a placeholder audio file
                return self._create_placeholder_audio(text, output_path)
                
        except Exception as e:
            print(f"Error generating speech: {str(e)}")
            return False
    
    def _check_espeak_available(self) -> bool:
        """Check if espeak is available on the system"""
        try:
            subprocess.run(['espeak', '--version'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _generate_with_espeak(self, text: str, voice: str, output_path: str) -> bool:
        """Generate speech using espeak"""
        try:
            # Map voice types to espeak voices
            espeak_voice = 'en+m3' if voice == 'male_voice' else 'en+f3'
            
            # Generate speech with espeak
            cmd = [
                'espeak',
                '-v', espeak_voice,
                '-s', '150',  # Speed
                '-w', output_path,  # Write to file
                text
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            return result.returncode == 0 and os.path.exists(output_path)
            
        except Exception as e:
            print(f"Error with espeak: {str(e)}")
            return False
    
    def _create_placeholder_audio(self, text: str, output_path: str) -> bool:
        """Create a placeholder audio file"""
        try:
            # Create a simple WAV file with silence
            # This is just a placeholder - in production use real TTS
            
            # Calculate duration based on text length (rough estimate)
            words = len(text.split())
            duration_seconds = max(2, words * 0.4)  # ~150 words per minute
            
            # Create silence using sox if available
            if self._check_sox_available():
                cmd = [
                    'sox', '-n', '-r', '22050', '-c', '1',
                    output_path, 'trim', '0.0', str(duration_seconds)
                ]
                result = subprocess.run(cmd, capture_output=True)
                return result.returncode == 0
            else:
                # Create a minimal WAV file header for silence
                return self._create_minimal_wav(output_path, duration_seconds)
                
        except Exception as e:
            print(f"Error creating placeholder audio: {str(e)}")
            return False
    
    def _check_sox_available(self) -> bool:
        """Check if sox is available on the system"""
        try:
            subprocess.run(['sox', '--version'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _create_minimal_wav(self, output_path: str, duration_seconds: float) -> bool:
        """Create a minimal WAV file with silence"""
        try:
            import wave
            import struct
            
            sample_rate = 22050
            num_samples = int(sample_rate * duration_seconds)
            
            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                
                # Write silence (zeros)
                for _ in range(num_samples):
                    wav_file.writeframes(struct.pack('<h', 0))
            
            return True
            
        except Exception as e:
            print(f"Error creating minimal WAV: {str(e)}")
            return False
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """Get the duration of an audio file in seconds"""
        try:
            if self._check_sox_available():
                # Use soxi to get duration
                cmd = ['soxi', '-D', audio_path]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    return float(result.stdout.strip())
            
            # Fallback: estimate based on file size (very rough)
            file_size = os.path.getsize(audio_path)
            # Assume 16-bit mono at 22050 Hz = ~44KB per second
            estimated_duration = file_size / 44100
            return max(1.0, estimated_duration)
            
        except Exception as e:
            print(f"Error getting audio duration: {str(e)}")
            return 1.0  # Default fallback
    
    def _combine_audio_segments(self, audio_segments: List[Dict], dialogue_id: str) -> str:
        """Combine multiple audio segments into a single podcast file"""
        try:
            final_filename = f"podcast_{dialogue_id}_{uuid.uuid4().hex[:8]}.wav"
            final_path = os.path.join(self.audio_output_dir, final_filename)
            
            if self._check_sox_available():
                # Use sox to concatenate audio files
                input_files = [segment['path'] for segment in audio_segments]
                cmd = ['sox'] + input_files + [final_path]
                
                result = subprocess.run(cmd, capture_output=True)
                if result.returncode == 0:
                    return final_path
            
            # Fallback: copy the first file (simplified)
            if audio_segments:
                import shutil
                shutil.copy2(audio_segments[0]['path'], final_path)
                return final_path
            
            return None
            
        except Exception as e:
            print(f"Error combining audio segments: {str(e)}")
            return None
    
    def _cleanup_temp_files(self, audio_segments: List[Dict]):
        """Clean up temporary audio files"""
        for segment in audio_segments:
            try:
                if os.path.exists(segment['path']):
                    os.remove(segment['path'])
            except Exception as e:
                print(f"Error cleaning up {segment['path']}: {str(e)}")
    
    def _save_podcast_record(self, dialogue_id: str, audio_path: str, duration: float) -> str:
        """Save or update podcast record in database"""
        try:
            # Check if podcast already exists
            existing_podcast = Podcast.query.filter_by(dialogue_id=dialogue_id).first()
            
            if existing_podcast:
                # Update existing podcast
                existing_podcast.audio_file_path = audio_path
                existing_podcast.duration = duration
                existing_podcast.status = 'completed'
                existing_podcast.published_at = datetime.utcnow()
                podcast_id = existing_podcast.id
            else:
                # Create new podcast
                dialogue = Dialogue.query.get(dialogue_id)
                topic = dialogue.topic if dialogue else None
                
                podcast = Podcast(
                    id=str(uuid.uuid4()),
                    title=f"AI Podcast: {topic.title if topic else 'Daily Discussion'}",
                    description=f"AI-generated podcast discussion about {topic.title if topic else 'current topics'}",
                    dialogue_id=dialogue_id,
                    audio_file_path=audio_path,
                    duration=duration,
                    status='completed',
                    published_at=datetime.utcnow()
                )
                
                db.session.add(podcast)
                podcast_id = podcast.id
            
            db.session.commit()
            return podcast_id
            
        except Exception as e:
            print(f"Error saving podcast record: {str(e)}")
            db.session.rollback()
            raise
    
    def get_available_voices(self) -> Dict:
        """Get available voice configurations"""
        return self.voice_configs
    
    def batch_synthesize_dialogues(self, dialogue_ids: List[str]) -> List[Dict]:
        """Synthesize multiple dialogues to audio"""
        results = []
        
        for dialogue_id in dialogue_ids:
            try:
                audio_path = self.synthesize_dialogue_to_audio(dialogue_id)
                
                if audio_path:
                    results.append({
                        'dialogue_id': dialogue_id,
                        'status': 'success',
                        'audio_path': audio_path
                    })
                else:
                    results.append({
                        'dialogue_id': dialogue_id,
                        'status': 'failed',
                        'audio_path': None
                    })
                    
            except Exception as e:
                results.append({
                    'dialogue_id': dialogue_id,
                    'status': 'error',
                    'error': str(e),
                    'audio_path': None
                })
        
        return results

