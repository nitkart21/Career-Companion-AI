"""
MongoDB Models
Document schemas for the application
"""
from datetime import datetime
from bson import ObjectId


def create_resume_document(filename, raw_text, extracted_data, ats_analysis):
    """Create resume document for MongoDB"""
    return {
        'filename': filename,
        'raw_text': raw_text,
        'extracted_data': extracted_data,
        'ats_analysis': ats_analysis,
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }


def create_interview_session_document(resume_id, session_data):
    """Create interview session document for MongoDB"""
    return {
        'resume_id': ObjectId(resume_id) if isinstance(resume_id, str) else resume_id,
        'mode': session_data.get('mode', 'chat'),
        'job_role': session_data.get('job_role'),
        'job_description': session_data.get('job_description'),
        'questions': session_data.get('questions', []),
        'answers': session_data.get('answers', []),
        'evaluations': session_data.get('evaluations', []),
        'current_question_index': session_data.get('current_question_index', 0),
        'status': session_data.get('status', 'in_progress'),
        'feedback': session_data.get('feedback'),
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }


def serialize_document(doc):
    """Convert MongoDB document to JSON-serializable format"""
    if doc is None:
        return None
    
    result = dict(doc)
    
    # Convert ObjectId to string
    if '_id' in result:
        result['_id'] = str(result['_id'])
    if 'resume_id' in result:
        result['resume_id'] = str(result['resume_id'])
    
    # Convert datetime to string
    for key in ['created_at', 'updated_at']:
        if key in result and isinstance(result[key], datetime):
            result[key] = result[key].isoformat()
    
    return result
