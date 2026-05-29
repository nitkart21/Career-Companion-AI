"""
Text-to-Speech Service
Generates audio from text using gTTS
"""
from gtts import gTTS
import os
import uuid
from config import Config


def generate_speech(text, lang='en'):
    """Generate audio file from text"""
    
    try:
        # Create unique filename
        filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        
        # Generate speech
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(filepath)
        
        return {
            'success': True,
            'filename': filename,
            'filepath': filepath
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def generate_question_audio(question_text):
    """Generate audio specifically for interview questions"""
    
    # Clean text for better speech
    cleaned_text = question_text.replace('**', '').replace('##', '').strip()
    
    return generate_speech(cleaned_text)


def cleanup_audio_file(filepath):
    """Remove audio file after use"""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
    except:
        pass
    return False
