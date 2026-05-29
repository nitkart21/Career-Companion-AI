"""
Job Recommender Service
Matches resumes with job descriptions using embeddings and similarity
"""
from data.job_data import SAMPLE_JOBS
import re


def calculate_skill_overlap(resume_skills, job_skills):
    """Calculate percentage of required skills matched"""
    resume_skills_lower = set(s.lower() for s in resume_skills)
    job_skills_lower = set(s.lower() for s in job_skills)
    
    if not job_skills_lower:
        return 0
    
    matched = resume_skills_lower.intersection(job_skills_lower)
    return len(matched) / len(job_skills_lower) * 100


def match_experience_level(resume_experience, job_experience):
    """Check if experience levels match"""
    exp_mapping = {
        'entry': ['entry', 'junior', 'fresher', '0-2'],
        'mid': ['mid', 'intermediate', '2-5', '3-5'],
        'senior': ['senior', 'lead', '5+', '7+', '10+']
    }
    
    resume_level = 'entry'
    job_level = 'entry'
    
    # Detect resume experience level from text
    resume_lower = str(resume_experience).lower()
    if any(x in resume_lower for x in ['senior', 'lead', 'principal', '5 years', '7 years', '10 years']):
        resume_level = 'senior'
    elif any(x in resume_lower for x in ['mid', '2 years', '3 years', '4 years']):
        resume_level = 'mid'
    
    # Detect job requirement level
    job_lower = job_experience.lower()
    if any(x in job_lower for x in exp_mapping['senior']):
        job_level = 'senior'
    elif any(x in job_lower for x in exp_mapping['mid']):
        job_level = 'mid'
    
    # Score based on match
    if resume_level == job_level:
        return 100
    elif (resume_level == 'senior' and job_level in ['mid', 'entry']) or \
         (resume_level == 'mid' and job_level == 'entry'):
        return 80  # Overqualified is okay
    else:
        return 50  # Underqualified


def calculate_match_score(resume_data, job):
    """Calculate overall match score between resume and job"""
    scores = {}
    
    # 1. Skill match (50%)
    resume_skills = resume_data.get('skills', {}).get('all', [])
    job_skills = job.get('required_skills', [])
    skill_score = calculate_skill_overlap(resume_skills, job_skills)
    scores['skills'] = skill_score * 0.5
    
    # 2. Experience level match (30%)
    resume_exp = resume_data.get('experience', {}).get('raw_text', '')
    job_exp = job.get('experience_level', 'entry')
    exp_score = match_experience_level(resume_exp, job_exp)
    scores['experience'] = exp_score * 0.3
    
    # 3. Role relevance (20%)
    # Basic keyword matching for role
    resume_text = str(resume_data).lower()
    job_title = job.get('title', '').lower()
    title_words = job_title.split()
    role_matches = sum(1 for word in title_words if word in resume_text)
    role_score = min(100, role_matches / len(title_words) * 100) if title_words else 50
    scores['role'] = role_score * 0.2
    
    total = sum(scores.values())
    
    return {
        'total_score': round(total, 1),
        'breakdown': {
            'skills': round(skill_score, 1),
            'experience': round(exp_score, 1),
            'role_relevance': round(role_score, 1)
        },
        'matched_skills': [s for s in resume_skills if s.lower() in [j.lower() for j in job_skills]],
        'missing_skills': [s for s in job_skills if s.lower() not in [r.lower() for r in resume_skills]]
    }


def recommend_jobs(resume_data, job_role=None, limit=5):
    """
    Recommend jobs based on resume data
    Returns top matching jobs with scores and reasoning
    """
    recommendations = []
    
    # Filter jobs by role if specified
    jobs_to_check = SAMPLE_JOBS
    if job_role:
        role_lower = job_role.lower()
        jobs_to_check = [j for j in SAMPLE_JOBS if role_lower in j['title'].lower()]
        if not jobs_to_check:
            jobs_to_check = SAMPLE_JOBS  # Fallback to all jobs
    
    # Calculate match score for each job
    for job in jobs_to_check:
        match = calculate_match_score(resume_data, job)
        
        recommendations.append({
            'job': job,
            'match_score': match['total_score'],
            'breakdown': match['breakdown'],
            'matched_skills': match['matched_skills'],
            'missing_skills': match['missing_skills'][:5],  # Limit missing skills shown
            'reason': generate_recommendation_reason(match, job)
        })
    
    # Sort by score and return top matches
    recommendations.sort(key=lambda x: x['match_score'], reverse=True)
    
    return recommendations[:limit]


def generate_recommendation_reason(match, job):
    """Generate human-readable reason for recommendation"""
    score = match['total_score']
    skills_matched = len(match['matched_skills'])
    
    if score >= 80:
        return f"Excellent match! You have {skills_matched} of the required skills. Your experience aligns well with this role."
    elif score >= 60:
        return f"Good match! You have {skills_matched} relevant skills. Consider highlighting your experience with {', '.join(match['matched_skills'][:3])}."
    elif score >= 40:
        return f"Moderate match. Focus on developing these skills: {', '.join(match['missing_skills'][:3])}"
    else:
        return f"This role requires skills you're still developing. Consider building: {', '.join(match['missing_skills'][:3])}"


def get_job_details(job_id):
    """Get detailed information about a specific job"""
    for job in SAMPLE_JOBS:
        if job['id'] == job_id:
            return job
    return None
