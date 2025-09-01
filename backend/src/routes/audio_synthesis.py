from flask import Blueprint, request, jsonify, send_file
from src.services.audio_synthesizer import AudioSynthesizer
from src.models.dialogue import Dialogue
from src.models.podcast import Podcast
import os

audio_synthesis_bp = Blueprint('audio_synthesis', __name__)

@audio_synthesis_bp.route('/audio/synthesize', methods=['POST'])
def synthesize_dialogue():
    """Synthesize a dialogue to audio"""
    try:
        data = request.get_json()
        dialogue_id = data.get('dialogue_id')
        
        if not dialogue_id:
            return jsonify({'error': 'dialogue_id is required'}), 400
        
        # Check if dialogue exists
        dialogue = Dialogue.query.get(dialogue_id)
        if not dialogue:
            return jsonify({'error': 'Dialogue not found'}), 404
        
        # Initialize synthesizer
        synthesizer = AudioSynthesizer()
        
        # Synthesize dialogue to audio
        audio_path = synthesizer.synthesize_dialogue_to_audio(dialogue_id)
        
        if audio_path:
            return jsonify({
                'message': 'Audio synthesis completed successfully',
                'dialogue_id': dialogue_id,
                'audio_path': audio_path
            })
        else:
            return jsonify({'error': 'Failed to synthesize audio'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/synthesize/batch', methods=['POST'])
def synthesize_batch():
    """Synthesize multiple dialogues to audio"""
    try:
        data = request.get_json()
        dialogue_ids = data.get('dialogue_ids', [])
        
        if not dialogue_ids:
            return jsonify({'error': 'dialogue_ids list is required'}), 400
        
        # Initialize synthesizer
        synthesizer = AudioSynthesizer()
        
        # Batch synthesize
        results = synthesizer.batch_synthesize_dialogues(dialogue_ids)
        
        successful = len([r for r in results if r['status'] == 'success'])
        
        return jsonify({
            'message': 'Batch audio synthesis completed',
            'total_dialogues': len(dialogue_ids),
            'successful': successful,
            'results': results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/voices', methods=['GET'])
def get_available_voices():
    """Get available voice configurations"""
    try:
        synthesizer = AudioSynthesizer()
        voices = synthesizer.get_available_voices()
        
        return jsonify({
            'voices': voices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/podcast/<podcast_id>/download', methods=['GET'])
def download_podcast_audio(podcast_id):
    """Download podcast audio file"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        
        if not podcast.audio_file_path or not os.path.exists(podcast.audio_file_path):
            return jsonify({'error': 'Audio file not found'}), 404
        
        return send_file(
            podcast.audio_file_path,
            as_attachment=True,
            download_name=f"{podcast.title.replace(' ', '_')}.wav",
            mimetype='audio/wav'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/podcast/<podcast_id>/stream', methods=['GET'])
def stream_podcast_audio(podcast_id):
    """Stream podcast audio file"""
    try:
        podcast = Podcast.query.get_or_404(podcast_id)
        
        if not podcast.audio_file_path or not os.path.exists(podcast.audio_file_path):
            return jsonify({'error': 'Audio file not found'}), 404
        
        return send_file(
            podcast.audio_file_path,
            mimetype='audio/wav'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/status', methods=['GET'])
def get_audio_status():
    """Get audio synthesis status and statistics"""
    try:
        from datetime import datetime, timedelta
        
        # Get recent statistics
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        total_podcasts = Podcast.query.count()
        completed_podcasts = Podcast.query.filter_by(status='completed').count()
        recent_podcasts = Podcast.query.filter(
            Podcast.created_at >= cutoff_date
        ).count()
        
        # Get pending synthesis jobs
        pending_dialogues = Dialogue.query.outerjoin(Podcast).filter(
            Podcast.id.is_(None)
        ).count()
        
        return jsonify({
            'status': 'operational',
            'statistics': {
                'total_podcasts': total_podcasts,
                'completed_podcasts': completed_podcasts,
                'recent_podcasts_7d': recent_podcasts,
                'pending_synthesis': pending_dialogues
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/auto-synthesize', methods=['POST'])
def auto_synthesize_latest():
    """Automatically synthesize the latest dialogue without audio"""
    try:
        # Find the most recent dialogue without a podcast
        latest_dialogue = Dialogue.query.outerjoin(Podcast).filter(
            Podcast.id.is_(None)
        ).order_by(Dialogue.created_at.desc()).first()
        
        if not latest_dialogue:
            return jsonify({'error': 'No dialogue found for synthesis'}), 404
        
        # Initialize synthesizer
        synthesizer = AudioSynthesizer()
        
        # Synthesize dialogue to audio
        audio_path = synthesizer.synthesize_dialogue_to_audio(latest_dialogue.id)
        
        if audio_path:
            return jsonify({
                'message': 'Latest dialogue synthesized successfully',
                'dialogue_id': latest_dialogue.id,
                'audio_path': audio_path
            })
        else:
            return jsonify({'error': 'Failed to synthesize latest dialogue'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@audio_synthesis_bp.route('/audio/test-synthesis', methods=['POST'])
def test_synthesis():
    """Test audio synthesis with sample text"""
    try:
        data = request.get_json() or {}
        test_text = data.get('text', 'Hello, this is a test of the audio synthesis system.')
        voice = data.get('voice', 'male_voice')
        
        synthesizer = AudioSynthesizer()
        
        # Create a temporary test file
        import uuid
        test_filename = f"test_{uuid.uuid4().hex[:8]}.wav"
        test_path = os.path.join(synthesizer.audio_output_dir, test_filename)
        
        success = synthesizer._generate_speech_simple(test_text, voice, test_path)
        
        if success and os.path.exists(test_path):
            return jsonify({
                'message': 'Test synthesis successful',
                'test_file': test_path,
                'text': test_text,
                'voice': voice
            })
        else:
            return jsonify({'error': 'Test synthesis failed'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

