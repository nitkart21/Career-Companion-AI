"""
Interview API Routes
Handles interview sessions, questions, answers, and feedback
"""
from flask import Blueprint, request, jsonify, send_file
from bson import ObjectId
from datetime import datetime

from services.interview_engine import create_session, get_next_question, get_adaptive_follow_up
from services.answer_evaluator import evaluate_answer
from services.feedback_generator import generate_full_feedback
from services.tts_service import generate_question_audio, cleanup_audio_file
from models.models import create_interview_session_document, serialize_document

interview_bp = Blueprint('interview', __name__)


@interview_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe audio using Gemini API (fallback for Web Speech API)"""
    import google.generativeai as genai
    from config import Config
    import tempfile
    import os

    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']

    try:
        # Save to temp file
        temp_path = os.path.join(Config.UPLOAD_FOLDER, 'temp_audio.webm')
        audio_file.save(temp_path)

        # Use Gemini to transcribe
        genai.configure(api_key=Config.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.0-flash')

        # Upload the audio file
        uploaded_file = genai.upload_file(temp_path, mime_type='audio/webm')

        response = model.generate_content([
            "Transcribe the following audio exactly as spoken. Return ONLY the transcribed text, nothing else. If you cannot hear any speech, return an empty string.",
            uploaded_file
        ])

        # Clean up
        try:
            os.remove(temp_path)
        except:
            pass

        transcript = response.text.strip() if response.text else ''

        return jsonify({
            'success': True,
            'transcript': transcript
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/start', methods=['POST'])
def start_interview():
    """Start a new interview session"""
    from app import db
    
    data = request.get_json() or {}
    resume_id = data.get('resume_id')
    job_role = data.get('job_role', 'Software Engineer')
    job_description = data.get('job_description')
    mode = data.get('mode', 'chat')  # 'chat' or 'voice'
    num_questions = data.get('num_questions', 10)
    
    if not resume_id:
        return jsonify({'error': 'resume_id is required'}), 400
    
    try:
        # Get resume from database
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        extracted_data = resume.get('extracted_data', {})
        
        # Create interview session
        session = create_session(
            extracted_data, 
            job_role, 
            job_description, 
            mode,
            num_questions
        )
        
        # Save session to database
        session_doc = create_interview_session_document(resume_id, session)
        result = db.interview_sessions.insert_one(session_doc)
        session_id = str(result.inserted_id)
        
        # Get first question
        first_question = get_next_question(session)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'greeting': session['greeting'],
            'mode': mode,
            'total_questions': session['total_questions'],
            'current_question': first_question
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<session_id>/answer', methods=['POST'])
def submit_answer(session_id):
    """Submit answer and get next question"""
    from app import db
    
    data = request.get_json() or {}
    answer = data.get('answer', '')
    
    if not answer:
        return jsonify({'error': 'Answer is required'}), 400
    
    try:
        # Get session from database
        session = db.interview_sessions.find_one({'_id': ObjectId(session_id)})
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        if session['status'] == 'completed':
            return jsonify({'error': 'Interview already completed'}), 400
        
        current_index = session['current_question_index']
        questions = session['questions']
        
        if current_index >= len(questions):
            return jsonify({'error': 'No more questions'}), 400
        
        # Get current question
        current_question = questions[current_index]
        
        # Get resume for context
        resume = db.resumes.find_one({'_id': session['resume_id']})
        extracted_data = resume.get('extracted_data', {}) if resume else {}
        
        # Evaluate the answer (internal, not shown to user)
        evaluation = evaluate_answer(
            current_question,
            answer,
            extracted_data,
            session.get('job_role')
        )
        
        # Store answer and evaluation
        answers = session.get('answers', [])
        answers.append(answer)
        
        evaluations = session.get('evaluations', [])
        evaluations.append({
            'question_index': current_index,
            'category': current_question.get('category'),
            'evaluation': evaluation.get('evaluation', {})
        })
        
        # Move to next question
        next_index = current_index + 1
        
        # Check if interview is complete
        is_complete = next_index >= len(questions)
        status = 'completed' if is_complete else 'in_progress'
        
        # Update session in database
        update_data = {
            'answers': answers,
            'evaluations': evaluations,
            'current_question_index': next_index,
            'status': status,
            'updated_at': datetime.utcnow()
        }
        
        db.interview_sessions.update_one(
            {'_id': ObjectId(session_id)},
            {'$set': update_data}
        )
        
        # Prepare response
        response = {
            'success': True,
            'questions_answered': len(answers),
            'total_questions': len(questions),
            'is_complete': is_complete
        }
        
        if not is_complete:
            # Get next question
            next_question = questions[next_index]
            
            # Generate adaptive follow-up
            follow_up = get_adaptive_follow_up(session, answer)
            
            response['follow_up'] = follow_up
            response['next_question'] = next_question
        else:
            response['message'] = 'Interview completed! You can now get your feedback.'
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<session_id>/question', methods=['GET'])
def get_current_question(session_id):
    """Get the current question"""
    from app import db
    
    try:
        session = db.interview_sessions.find_one({'_id': ObjectId(session_id)})
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        current_index = session['current_question_index']
        questions = session['questions']
        
        if current_index >= len(questions):
            return jsonify({
                'success': True,
                'is_complete': True,
                'message': 'No more questions'
            })
        
        return jsonify({
            'success': True,
            'current_question': questions[current_index],
            'question_number': current_index + 1,
            'total_questions': len(questions)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<session_id>/tts', methods=['GET'])
def get_question_audio(session_id):
    """Get audio for current question (voice mode)"""
    from app import db
    
    try:
        session = db.interview_sessions.find_one({'_id': ObjectId(session_id)})
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        current_index = session['current_question_index']
        questions = session['questions']
        
        if current_index >= len(questions):
            return jsonify({'error': 'No more questions'}), 400
        
        question_text = questions[current_index]['question']
        
        # Generate audio
        result = generate_question_audio(question_text)
        
        if result['success']:
            return send_file(
                result['filepath'],
                mimetype='audio/mpeg',
                as_attachment=False
            )
        else:
            return jsonify({'error': result.get('error', 'Failed to generate audio')}), 500
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<session_id>/feedback', methods=['GET'])
def get_feedback(session_id):
    """Get interview feedback"""
    from app import db
    
    try:
        session = db.interview_sessions.find_one({'_id': ObjectId(session_id)})
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        # Allow feedback even if not complete
        answers = session.get('answers', [])
        if len(answers) == 0:
            return jsonify({'error': 'No answers submitted yet'}), 400
        
        # Get resume for context
        resume = db.resumes.find_one({'_id': session['resume_id']})
        extracted_data = resume.get('extracted_data', {}) if resume else {}
        
        # Generate feedback
        feedback = generate_full_feedback(
            session,
            session.get('evaluations', []),
            extracted_data
        )
        
        # Save feedback to session
        db.interview_sessions.update_one(
            {'_id': ObjectId(session_id)},
            {'$set': {'feedback': feedback, 'updated_at': datetime.utcnow()}}
        )
        
        return jsonify({
            'success': True,
            'feedback': feedback
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<session_id>/status', methods=['GET'])
def get_session_status(session_id):
    """Get interview session status"""
    from app import db
    
    try:
        session = db.interview_sessions.find_one({'_id': ObjectId(session_id)})
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        return jsonify({
            'success': True,
            'session': serialize_document(session)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
