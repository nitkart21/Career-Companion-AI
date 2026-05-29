"""
Resume API Routes
Handles resume upload, parsing, and ATS analysis
"""
from flask import Blueprint, request, jsonify, current_app
import os
from werkzeug.utils import secure_filename
from bson import ObjectId

from services.resume_parser import parse_resume
from services.nlp_extractor import extract_all
from services.ats_analyzer import analyze_resume
from models.models import create_resume_document, serialize_document

resume_bp = Blueprint('resume', __name__)


def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = {'pdf'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@resume_bp.route('/upload', methods=['POST'])
def upload_resume():
    """Upload and analyze a resume PDF"""
    from app import db
    
    # Check if file is present
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400
    
    try:
        # Save the file
        filename = secure_filename(file.filename)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Parse the resume
        parsed = parse_resume(filepath)
        
        # Extract information using NLP
        extracted = extract_all(parsed)
        
        # Get optional job role and description for ATS analysis
        job_role = request.form.get('job_role')
        job_description = request.form.get('job_description')
        
        # Perform ATS analysis
        ats_analysis = analyze_resume(
            parsed['raw_text'], 
            extracted, 
            job_description, 
            job_role
        )
        
        # Save to MongoDB
        resume_doc = create_resume_document(
            filename, 
            parsed['raw_text'], 
            extracted, 
            ats_analysis
        )
        result = db.resumes.insert_one(resume_doc)
        resume_id = str(result.inserted_id)
        
        # Clean up uploaded file (optional - keep for reference)
        # os.remove(filepath)
        
        return jsonify({
            'success': True,
            'resume_id': resume_id,
            'filename': filename,
            'extracted_data': extracted,
            'ats_analysis': ats_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resume_bp.route('/<resume_id>', methods=['GET'])
def get_resume(resume_id):
    """Get resume data by ID"""
    from app import db
    
    try:
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        return jsonify({
            'success': True,
            'resume': serialize_document(resume)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resume_bp.route('/<resume_id>/analysis', methods=['GET'])
def get_analysis(resume_id):
    """Get ATS analysis for a resume"""
    from app import db
    
    try:
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        return jsonify({
            'success': True,
            'ats_analysis': resume.get('ats_analysis', {}),
            'extracted_data': resume.get('extracted_data', {})
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resume_bp.route('/<resume_id>/reanalyze', methods=['POST'])
def reanalyze_resume(resume_id):
    """Re-analyze resume with different job role/description"""
    from app import db
    
    try:
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        data = request.get_json() or {}
        job_role = data.get('job_role')
        job_description = data.get('job_description')
        
        # Re-run ATS analysis
        ats_analysis = analyze_resume(
            resume['raw_text'],
            resume['extracted_data'],
            job_description,
            job_role
        )
        
        # Update in database
        db.resumes.update_one(
            {'_id': ObjectId(resume_id)},
            {'$set': {'ats_analysis': ats_analysis}}
        )
        
        return jsonify({
            'success': True,
            'ats_analysis': ats_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
