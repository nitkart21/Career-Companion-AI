"""
Job API Routes
Handles job recommendations and matching
"""
from flask import Blueprint, request, jsonify
from bson import ObjectId

from services.job_recommender import recommend_jobs, get_job_details
from data.job_data import get_all_jobs, get_job_by_id, get_jobs_by_role

job_bp = Blueprint('jobs', __name__)


@job_bp.route('/all', methods=['GET'])
def list_jobs():
    """Get all available jobs"""
    jobs = get_all_jobs()
    return jsonify({
        'success': True,
        'count': len(jobs),
        'jobs': jobs
    })


@job_bp.route('/search', methods=['GET'])
def search_jobs():
    """Search jobs by role"""
    role = request.args.get('role', '')
    
    if not role:
        return jsonify({'error': 'Role parameter is required'}), 400
    
    jobs = get_jobs_by_role(role)
    
    return jsonify({
        'success': True,
        'count': len(jobs),
        'jobs': jobs
    })


@job_bp.route('/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get job details by ID"""
    job = get_job_by_id(job_id)
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify({
        'success': True,
        'job': job
    })


@job_bp.route('/recommend', methods=['POST'])
def get_recommendations():
    """Get job recommendations based on resume"""
    from app import db
    
    data = request.get_json() or {}
    resume_id = data.get('resume_id')
    job_role = data.get('job_role')
    limit = data.get('limit', 5)
    
    if not resume_id:
        return jsonify({'error': 'resume_id is required'}), 400
    
    try:
        # Get resume from database
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        extracted_data = resume.get('extracted_data', {})
        
        # Get recommendations
        recommendations = recommend_jobs(extracted_data, job_role, limit)
        
        # Format response
        formatted_recommendations = []
        for rec in recommendations:
            formatted_recommendations.append({
                'job': rec['job'],
                'match_score': rec['match_score'],
                'breakdown': rec['breakdown'],
                'matched_skills': rec['matched_skills'],
                'missing_skills': rec['missing_skills'],
                'reason': rec['reason']
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_recommendations),
            'recommendations': formatted_recommendations
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@job_bp.route('/match-score', methods=['POST'])
def calculate_match_score():
    """Calculate match score between resume and specific job"""
    from app import db
    from services.job_recommender import calculate_match_score
    
    data = request.get_json() or {}
    resume_id = data.get('resume_id')
    job_id = data.get('job_id')
    
    if not resume_id or not job_id:
        return jsonify({'error': 'resume_id and job_id are required'}), 400
    
    try:
        # Get resume
        resume = db.resumes.find_one({'_id': ObjectId(resume_id)})
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        # Get job
        job = get_job_by_id(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        # Calculate match
        match = calculate_match_score(resume.get('extracted_data', {}), job)
        
        return jsonify({
            'success': True,
            'job': job,
            'match': match
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
