"""
ATS Analyzer Service
Calculates ATS compatibility score and provides improvement suggestions
"""
import re
from collections import Counter


# ATS-friendly action verbs
ACTION_VERBS = {
    'achieved', 'administered', 'analyzed', 'built', 'collaborated', 'created',
    'delivered', 'designed', 'developed', 'enhanced', 'established', 'executed',
    'generated', 'implemented', 'improved', 'increased', 'initiated', 'launched',
    'led', 'managed', 'optimized', 'orchestrated', 'planned', 'produced',
    'reduced', 'resolved', 'spearheaded', 'streamlined', 'supervised', 'transformed'
}

# Common ATS keywords by role
ROLE_KEYWORDS = {
    'software engineer': [
        'software development', 'programming', 'algorithms', 'data structures',
        'debugging', 'testing', 'code review', 'version control', 'agile',
        'full stack', 'backend', 'frontend', 'api', 'database', 'cloud'
    ],
    'data scientist': [
        'machine learning', 'data analysis', 'statistics', 'python', 'sql',
        'visualization', 'modeling', 'deep learning', 'tensorflow', 'pandas',
        'predictive analytics', 'data mining', 'big data', 'algorithms'
    ],
    'product manager': [
        'product strategy', 'roadmap', 'stakeholder', 'user research', 'agile',
        'scrum', 'prioritization', 'metrics', 'kpis', 'cross-functional',
        'product lifecycle', 'market analysis', 'requirements'
    ],
    'web developer': [
        'html', 'css', 'javascript', 'react', 'angular', 'vue', 'node.js',
        'responsive design', 'api integration', 'frontend', 'backend',
        'web applications', 'ui/ux', 'typescript', 'git'
    ],
    'devops engineer': [
        'ci/cd', 'docker', 'kubernetes', 'aws', 'azure', 'terraform',
        'jenkins', 'automation', 'linux', 'monitoring', 'infrastructure',
        'deployment', 'cloud', 'scripting', 'security'
    ],
    'data analyst': [
        'data analysis', 'sql', 'excel', 'visualization', 'tableau', 'power bi',
        'reporting', 'statistics', 'python', 'r', 'business intelligence',
        'dashboards', 'data cleaning', 'insights'
    ]
}


def calculate_keyword_match(resume_text, job_description=None, job_role=None):
    """Calculate keyword match percentage"""
    resume_lower = resume_text.lower()
    
    # Get keywords to check
    keywords_to_check = []
    
    if job_description:
        # Extract keywords from job description
        words = re.findall(r'\b[a-z]+\b', job_description.lower())
        # Filter common words and get meaningful ones
        keywords_to_check = [w for w in words if len(w) > 3]
    
    if job_role and job_role.lower() in ROLE_KEYWORDS:
        keywords_to_check.extend(ROLE_KEYWORDS[job_role.lower()])
    
    if not keywords_to_check:
        # Default to software engineer keywords
        keywords_to_check = ROLE_KEYWORDS.get('software engineer', [])
    
    # Calculate match
    matched = []
    missing = []
    
    for keyword in set(keywords_to_check):
        if keyword.lower() in resume_lower:
            matched.append(keyword)
        else:
            missing.append(keyword)
    
    total = len(set(keywords_to_check))
    match_percentage = (len(matched) / total * 100) if total > 0 else 0
    
    return {
        'matched': matched,
        'missing': missing[:20],  # Limit missing keywords
        'percentage': round(match_percentage, 1)
    }


def check_action_verbs(resume_text):
    """Check for action verbs usage"""
    resume_lower = resume_text.lower()
    found_verbs = []
    
    for verb in ACTION_VERBS:
        if verb in resume_lower:
            found_verbs.append(verb.title())
    
    return {
        'found': found_verbs,
        'count': len(found_verbs),
        'suggestion': "Good use of action verbs!" if len(found_verbs) >= 5 
                      else "Consider using more action verbs like: achieved, implemented, developed, optimized"
    }


def check_formatting(resume_text):
    """Check for ATS-friendly formatting"""
    issues = []
    suggestions = []
    
    # Check for bullet points (good)
    if '•' in resume_text or '-' in resume_text:
        pass
    else:
        issues.append("No bullet points detected")
        suggestions.append("Use bullet points to organize information")
    
    # Check length
    word_count = len(resume_text.split())
    if word_count < 200:
        issues.append("Resume appears too short")
        suggestions.append("Add more detail about your experience and skills")
    elif word_count > 1500:
        issues.append("Resume may be too long")
        suggestions.append("Consider condensing to 1-2 pages")
    
    # Check for contact info
    if not re.search(r'@.*\.', resume_text):
        issues.append("Email address not clearly visible")
        suggestions.append("Ensure email is prominently displayed")
    
    # Check for dates
    date_count = len(re.findall(r'\d{4}', resume_text))
    if date_count < 2:
        issues.append("Few dates found")
        suggestions.append("Include dates for all positions and education")
    
    return {
        'issues': issues,
        'suggestions': suggestions,
        'is_ats_friendly': len(issues) <= 1
    }


def calculate_ats_score(resume_text, extracted_data, job_description=None, job_role=None):
    """
    Calculate overall ATS compatibility score (0-100)
    """
    scores = {}
    
    # 1. Keyword Match (40%)
    keyword_result = calculate_keyword_match(resume_text, job_description, job_role)
    scores['keyword_match'] = keyword_result['percentage'] * 0.4
    
    # 2. Skills Count (25%)
    skills = extracted_data.get('skills', {})
    tech_skills = len(skills.get('technical', []))
    skill_score = min(100, tech_skills * 10)  # Cap at 100
    scores['skills'] = skill_score * 0.25
    
    # 3. Action Verbs (15%)
    verb_result = check_action_verbs(resume_text)
    verb_score = min(100, verb_result['count'] * 15)
    scores['action_verbs'] = verb_score * 0.15
    
    # 4. Formatting (20%)
    format_result = check_formatting(resume_text)
    format_score = 100 if format_result['is_ats_friendly'] else 60
    scores['formatting'] = format_score * 0.2
    
    # Calculate total
    total_score = sum(scores.values())
    
    return {
        'overall_score': round(total_score, 1),
        'breakdown': {
            'keyword_match': round(scores['keyword_match'] / 0.4, 1),
            'skills': round(scores['skills'] / 0.25, 1),
            'action_verbs': round(scores['action_verbs'] / 0.15, 1),
            'formatting': round(scores['formatting'] / 0.2, 1)
        },
        'keyword_analysis': keyword_result,
        'action_verbs': verb_result,
        'formatting': format_result
    }


def generate_suggestions(ats_result, extracted_data):
    """Generate improvement suggestions based on ATS analysis"""
    suggestions = []
    
    # Keyword suggestions
    if ats_result['keyword_analysis']['percentage'] < 50:
        missing = ats_result['keyword_analysis']['missing'][:5]
        suggestions.append({
            'category': 'Keywords',
            'priority': 'High',
            'suggestion': f"Add these missing keywords: {', '.join(missing)}"
        })
    
    # Skills suggestions
    tech_skills = extracted_data.get('skills', {}).get('technical', [])
    if len(tech_skills) < 5:
        suggestions.append({
            'category': 'Skills',
            'priority': 'High',
            'suggestion': "Add more technical skills. Include programming languages, frameworks, and tools you know."
        })
    
    # Action verbs
    if ats_result['action_verbs']['count'] < 5:
        suggestions.append({
            'category': 'Action Verbs',
            'priority': 'Medium',
            'suggestion': "Start bullet points with action verbs like 'Developed', 'Implemented', 'Managed', 'Optimized'"
        })
    
    # Formatting
    for fmt_suggestion in ats_result['formatting']['suggestions']:
        suggestions.append({
            'category': 'Formatting',
            'priority': 'Medium',
            'suggestion': fmt_suggestion
        })
    
    # Projects
    projects = extracted_data.get('projects', {}).get('items', [])
    if len(projects) < 2:
        suggestions.append({
            'category': 'Projects',
            'priority': 'Medium',
            'suggestion': "Add 2-3 relevant projects with technologies used and impact achieved"
        })
    
    return suggestions


def analyze_resume(resume_text, extracted_data, job_description=None, job_role=None):
    """
    Main ATS analysis function
    Returns complete ATS analysis with score and suggestions
    """
    # Calculate ATS score
    ats_result = calculate_ats_score(resume_text, extracted_data, job_description, job_role)
    
    # Generate suggestions
    suggestions = generate_suggestions(ats_result, extracted_data)
    
    return {
        'score': ats_result['overall_score'],
        'breakdown': ats_result['breakdown'],
        'keyword_analysis': ats_result['keyword_analysis'],
        'suggestions': suggestions,
        'formatting': ats_result['formatting']
    }
