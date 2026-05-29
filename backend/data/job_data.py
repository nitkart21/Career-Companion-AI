"""
Sample Job Data
Contains job descriptions for matching with resumes
"""

SAMPLE_JOBS = [
    {
        'id': 'job_001',
        'title': 'Software Engineer',
        'company': 'TechCorp Inc.',
        'location': 'Bangalore, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (2-5 years)',
        'salary_range': '₹12-18 LPA',
        'description': 'We are looking for a Software Engineer to join our team and help build scalable applications.',
        'required_skills': ['Python', 'JavaScript', 'React', 'Node.js', 'SQL', 'Git', 'REST API', 'Agile'],
        'nice_to_have': ['Docker', 'AWS', 'TypeScript', 'MongoDB'],
        'responsibilities': [
            'Design and develop web applications',
            'Write clean, maintainable code',
            'Participate in code reviews',
            'Collaborate with cross-functional teams'
        ]
    },
    {
        'id': 'job_002',
        'title': 'Data Scientist',
        'company': 'DataMinds AI',
        'location': 'Hyderabad, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (3-5 years)',
        'salary_range': '₹15-25 LPA',
        'description': 'Join our data science team to build ML models that drive business decisions.',
        'required_skills': ['Python', 'Machine Learning', 'SQL', 'Pandas', 'TensorFlow', 'Statistics', 'Data Analysis'],
        'nice_to_have': ['Deep Learning', 'NLP', 'Spark', 'AWS', 'Tableau'],
        'responsibilities': [
            'Develop and deploy ML models',
            'Analyze large datasets',
            'Present insights to stakeholders',
            'Improve model performance'
        ]
    },
    {
        'id': 'job_003',
        'title': 'Frontend Developer',
        'company': 'WebWorks Studio',
        'location': 'Mumbai, India',
        'type': 'Full-time',
        'experience_level': 'Entry-level (0-2 years)',
        'salary_range': '₹6-10 LPA',
        'description': 'Looking for a passionate Frontend Developer to create stunning user interfaces.',
        'required_skills': ['HTML', 'CSS', 'JavaScript', 'React', 'Git', 'Responsive Design'],
        'nice_to_have': ['TypeScript', 'Next.js', 'Tailwind', 'Figma'],
        'responsibilities': [
            'Build responsive web interfaces',
            'Implement UI designs',
            'Optimize web performance',
            'Write reusable components'
        ]
    },
    {
        'id': 'job_004',
        'title': 'Backend Developer',
        'company': 'CloudSys Technologies',
        'location': 'Pune, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (2-4 years)',
        'salary_range': '₹10-16 LPA',
        'description': 'Seeking a Backend Developer to build robust server-side applications.',
        'required_skills': ['Python', 'Django', 'PostgreSQL', 'REST API', 'Docker', 'Git'],
        'nice_to_have': ['Redis', 'Kubernetes', 'AWS', 'Microservices'],
        'responsibilities': [
            'Design and implement APIs',
            'Manage databases',
            'Ensure application security',
            'Write unit tests'
        ]
    },
    {
        'id': 'job_005',
        'title': 'Full Stack Developer',
        'company': 'InnovateTech',
        'location': 'Chennai, India',
        'type': 'Full-time',
        'experience_level': 'Senior (5+ years)',
        'salary_range': '₹20-30 LPA',
        'description': 'Senior Full Stack Developer needed to lead development of enterprise applications.',
        'required_skills': ['JavaScript', 'React', 'Node.js', 'Python', 'MongoDB', 'AWS', 'Docker', 'CI/CD'],
        'nice_to_have': ['Kubernetes', 'Terraform', 'GraphQL', 'Leadership'],
        'responsibilities': [
            'Lead technical architecture decisions',
            'Mentor junior developers',
            'Build end-to-end features',
            'Improve development processes'
        ]
    },
    {
        'id': 'job_006',
        'title': 'DevOps Engineer',
        'company': 'ScaleUp Systems',
        'location': 'Bangalore, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (3-5 years)',
        'salary_range': '₹14-22 LPA',
        'description': 'DevOps Engineer to automate and improve our deployment pipelines.',
        'required_skills': ['Linux', 'Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Terraform', 'Python', 'Git'],
        'nice_to_have': ['Ansible', 'Jenkins', 'Monitoring', 'Security'],
        'responsibilities': [
            'Manage cloud infrastructure',
            'Automate deployments',
            'Monitor system health',
            'Implement security best practices'
        ]
    },
    {
        'id': 'job_007',
        'title': 'Machine Learning Engineer',
        'company': 'AI Solutions Ltd',
        'location': 'Delhi, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (2-4 years)',
        'salary_range': '₹18-28 LPA',
        'description': 'ML Engineer to develop and deploy production ML systems.',
        'required_skills': ['Python', 'TensorFlow', 'PyTorch', 'Machine Learning', 'Deep Learning', 'Docker', 'SQL'],
        'nice_to_have': ['MLOps', 'Kubernetes', 'Computer Vision', 'NLP'],
        'responsibilities': [
            'Build ML pipelines',
            'Deploy models to production',
            'Optimize model performance',
            'Collaborate with data scientists'
        ]
    },
    {
        'id': 'job_008',
        'title': 'Data Analyst',
        'company': 'InsightHub Analytics',
        'location': 'Noida, India',
        'type': 'Full-time',
        'experience_level': 'Entry-level (0-2 years)',
        'salary_range': '₹5-8 LPA',
        'description': 'Data Analyst to transform data into actionable business insights.',
        'required_skills': ['SQL', 'Excel', 'Python', 'Data Analysis', 'Tableau', 'Statistics'],
        'nice_to_have': ['Power BI', 'R', 'Machine Learning'],
        'responsibilities': [
            'Analyze business data',
            'Create dashboards and reports',
            'Identify trends and patterns',
            'Present findings to teams'
        ]
    },
    {
        'id': 'job_009',
        'title': 'Python Developer',
        'company': 'PyTech Solutions',
        'location': 'Gurgaon, India',
        'type': 'Full-time',
        'experience_level': 'Mid-level (2-4 years)',
        'salary_range': '₹10-15 LPA',
        'description': 'Python Developer for building backend services and automation tools.',
        'required_skills': ['Python', 'Flask', 'Django', 'SQL', 'REST API', 'Git', 'Linux'],
        'nice_to_have': ['FastAPI', 'Celery', 'Redis', 'Docker'],
        'responsibilities': [
            'Develop Python applications',
            'Build REST APIs',
            'Write automated scripts',
            'Maintain code quality'
        ]
    },
    {
        'id': 'job_010',
        'title': 'Cloud Engineer',
        'company': 'CloudFirst Inc.',
        'location': 'Bangalore, India',
        'type': 'Full-time',
        'experience_level': 'Senior (4-7 years)',
        'salary_range': '₹22-35 LPA',
        'description': 'Cloud Engineer to design and manage enterprise cloud infrastructure.',
        'required_skills': ['AWS', 'Azure', 'Terraform', 'Docker', 'Kubernetes', 'Linux', 'Python', 'Networking'],
        'nice_to_have': ['GCP', 'Security', 'Cost Optimization', 'Certification'],
        'responsibilities': [
            'Design cloud architecture',
            'Manage multi-cloud environments',
            'Implement security controls',
            'Optimize cloud costs'
        ]
    }
]


def get_all_jobs():
    """Get all available jobs"""
    return SAMPLE_JOBS


def get_job_by_id(job_id):
    """Get job by ID"""
    for job in SAMPLE_JOBS:
        if job['id'] == job_id:
            return job
    return None


def get_jobs_by_role(role):
    """Filter jobs by role/title"""
    role_lower = role.lower()
    return [job for job in SAMPLE_JOBS if role_lower in job['title'].lower()]


def get_all_skills():
    """Get unique list of all skills across jobs"""
    skills = set()
    for job in SAMPLE_JOBS:
        skills.update(job.get('required_skills', []))
        skills.update(job.get('nice_to_have', []))
    return sorted(list(skills))
