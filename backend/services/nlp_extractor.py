"""
NLP Extractor Service
Uses spaCy and NLTK for extracting skills, experience, education from resumes
"""
import re
import spacy
from collections import defaultdict

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Model not installed, will be handled in setup
    nlp = None

# Common tech skills list for matching
TECH_SKILLS = {
    # Programming Languages
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust', 
    'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'bash', 'shell',
    
    # Web Technologies
    'html', 'css', 'react', 'angular', 'vue', 'node.js', 'nodejs', 'express', 
    'django', 'flask', 'fastapi', 'spring', 'asp.net', 'jquery', 'bootstrap',
    'tailwind', 'next.js', 'nextjs', 'nuxt', 'svelte',
    
    # Databases
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'oracle',
    'sqlite', 'cassandra', 'dynamodb', 'firebase', 'neo4j',
    
    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'jenkins',
    'terraform', 'ansible', 'ci/cd', 'git', 'github', 'gitlab', 'bitbucket',
    
    # AI/ML
    'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'keras',
    'scikit-learn', 'pandas', 'numpy', 'nlp', 'computer vision', 'opencv',
    'neural networks', 'data science', 'ai', 'artificial intelligence',
    
    # Tools & Others
    'linux', 'unix', 'windows', 'macos', 'agile', 'scrum', 'jira', 'confluence',
    'figma', 'photoshop', 'api', 'rest', 'graphql', 'microservices', 'testing',
    'unit testing', 'selenium', 'cypress', 'postman'
}

# Soft skills
SOFT_SKILLS = {
    'leadership', 'communication', 'teamwork', 'problem solving', 'analytical',
    'critical thinking', 'time management', 'project management', 'collaboration',
    'adaptability', 'creativity', 'attention to detail', 'organization',
    'presentation', 'negotiation', 'decision making', 'mentoring'
}


def extract_email(text):
    """Extract email addresses from text"""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = re.findall(email_pattern, text)
    return matches[0] if matches else None


def extract_phone(text):
    """Extract phone numbers from text"""
    phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{3,4}[-\s\.]?[0-9]{4,6}'
    matches = re.findall(phone_pattern, text)
    return matches[0] if matches else None


def extract_skills(text):
    """Extract technical and soft skills from text"""
    text_lower = text.lower()
    
    found_tech_skills = []
    found_soft_skills = []
    
    # Check for tech skills
    for skill in TECH_SKILLS:
        if skill in text_lower:
            found_tech_skills.append(skill.title())
    
    # Check for soft skills
    for skill in SOFT_SKILLS:
        if skill in text_lower:
            found_soft_skills.append(skill.title())
    
    return {
        'technical': list(set(found_tech_skills)),
        'soft': list(set(found_soft_skills)),
        'all': list(set(found_tech_skills + found_soft_skills))
    }


def extract_experience(text, sections=None):
    """Extract work experience details"""
    experience_text = sections.get('experience', text) if sections else text
    
    experiences = []
    
    # Pattern for dates (e.g., "Jan 2020 - Present", "2019-2022")
    date_pattern = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?\s*\d{4}\s*[-–]\s*(?:Present|Current|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?\s*\d{4})'
    
    # Find all date ranges
    dates = re.findall(date_pattern, experience_text, re.IGNORECASE)
    
    # Use spaCy for organization extraction if available
    if nlp:
        doc = nlp(experience_text[:5000])  # Limit text size
        organizations = [ent.text for ent in doc.ents if ent.label_ == 'ORG']
    else:
        organizations = []
    
    return {
        'dates': dates[:10],  # Limit to 10 entries
        'organizations': list(set(organizations))[:10],
        'raw_text': experience_text[:2000]  # Limit size
    }


def extract_education(text, sections=None):
    """Extract education details"""
    education_text = sections.get('education', text) if sections else text
    
    education = {
        'degrees': [],
        'institutions': [],
        'raw_text': education_text[:1000]
    }
    
    # Common degree patterns
    degree_patterns = [
        r'(?:Bachelor|B\.?S\.?|B\.?A\.?|B\.?E\.?|B\.?Tech)',
        r'(?:Master|M\.?S\.?|M\.?A\.?|M\.?E\.?|M\.?Tech|MBA)',
        r'(?:Ph\.?D\.?|Doctorate)',
        r'(?:Associate|Diploma|Certificate)'
    ]
    
    for pattern in degree_patterns:
        matches = re.findall(pattern, education_text, re.IGNORECASE)
        education['degrees'].extend(matches)
    
    education['degrees'] = list(set(education['degrees']))
    
    # Use spaCy for institution extraction if available
    if nlp:
        doc = nlp(education_text[:3000])
        institutions = [ent.text for ent in doc.ents if ent.label_ in ['ORG', 'GPE']]
        education['institutions'] = list(set(institutions))[:5]
    
    return education


def extract_projects(text, sections=None):
    """Extract project details"""
    project_text = sections.get('projects', text) if sections else text
    
    # Simple project extraction - look for bullet points or numbered items
    project_lines = [line.strip() for line in project_text.split('\n') 
                     if line.strip() and len(line.strip()) > 20]
    
    return {
        'items': project_lines[:10],  # Limit to 10 projects
        'raw_text': project_text[:1500]
    }


def extract_all(parsed_resume):
    """
    Main extraction function
    Takes parsed resume data and extracts all relevant information
    """
    text = parsed_resume.get('raw_text', '')
    sections = parsed_resume.get('sections', {})
    
    # Extract all components
    extracted = {
        'contact': {
            'email': extract_email(text),
            'phone': extract_phone(text)
        },
        'skills': extract_skills(text),
        'experience': extract_experience(text, sections),
        'education': extract_education(text, sections),
        'projects': extract_projects(text, sections)
    }
    
    return extracted
