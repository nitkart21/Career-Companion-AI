"""
Interview Engine Service
Generates questions and manages interview sessions using Gemini LLM
"""
import google.generativeai as genai
from config import Config
import random
import json
import re

# Configure Gemini
genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')


def create_interview_prompt(resume_data, job_role, job_description, category, difficulty, previous_questions):
    """Create prompt for generating interview questions"""
    
    skills = resume_data.get('skills', {}).get('all', [])
    projects = resume_data.get('projects', {}).get('items', [])
    experience = resume_data.get('experience', {}).get('raw_text', '')[:500]
    
    category_instructions = {
        'technical': 'Ask a technical question about programming, algorithms, system design, or specific technologies.',
        'project': 'Ask about a specific project from the resume, its challenges, technologies used, or outcomes.',
        'role': 'Ask a question specific to the job role requirements and responsibilities.',
        'behavioral': 'Ask a behavioral/HR question about teamwork, leadership, challenges, or career goals.'
    }
    
    difficulty_instructions = {
        'easy': 'Make the question straightforward and suitable for entry-level candidates.',
        'medium': 'Make the question moderately challenging, testing deeper understanding.',
        'hard': 'Make this a challenging question that tests advanced knowledge and problem-solving.'
    }
    
    previous_q_text = '\n'.join([f"- {q}" for q in previous_questions[-5:]]) if previous_questions else "None yet"
    
    prompt = f"""You are a professional technical interviewer conducting a mock interview.

CANDIDATE INFORMATION:
- Skills: {', '.join(skills[:15])}
- Projects: {'; '.join(projects[:3]) if projects else 'Not specified'}
- Experience Summary: {experience[:300]}

JOB ROLE: {job_role or 'Software Engineer'}
JOB DESCRIPTION: {job_description[:500] if job_description else 'General software development role'}

QUESTION REQUIREMENTS:
- Category: {category.upper()} - {category_instructions.get(category, category_instructions['technical'])}
- Difficulty: {difficulty.upper()} - {difficulty_instructions.get(difficulty, difficulty_instructions['medium'])}

PREVIOUS QUESTIONS ASKED (DO NOT REPEAT):
{previous_q_text}

Generate ONE interview question. Requirements:
1. Question must be relevant to the candidate's background
2. Question must match the specified category and difficulty
3. Do not repeat any previous questions
4. Keep the question concise (1-3 sentences max)
5. For voice mode, ensure the question sounds natural when spoken

Return ONLY the interview question, nothing else."""

    return prompt


def generate_question(resume_data, job_role=None, job_description=None, 
                      category='technical', difficulty='medium', previous_questions=None):
    """Generate a single interview question using Gemini"""
    
    if previous_questions is None:
        previous_questions = []
    
    prompt = create_interview_prompt(
        resume_data, job_role, job_description, 
        category, difficulty, previous_questions
    )
    
    try:
        response = model.generate_content(prompt)
        question = response.text.strip()
        
        # Clean up the question
        question = question.replace('**', '').replace('##', '').strip()
        if question.startswith('"') and question.endswith('"'):
            question = question[1:-1]
        
        return question
    except Exception as e:
        # Fallback questions if API fails
        fallback_questions = {
            'technical': [
                "Can you explain how you would design a REST API for a user management system?",
                "What's the difference between SQL and NoSQL databases? When would you use each?",
                "Explain how you handle error handling in your code."
            ],
            'project': [
                "Tell me about a challenging project you worked on. What was your role?",
                "Describe a project where you had to learn a new technology quickly.",
                "What's the most impactful project you've completed?"
            ],
            'role': [
                "Why are you interested in this role?",
                "What do you think are the key skills needed for this position?",
                "How does your experience align with this job?"
            ],
            'behavioral': [
                "Tell me about a time you had to meet a tight deadline.",
                "Describe a situation where you disagreed with a team member. How did you resolve it?",
                "What's your approach to learning new technologies?"
            ]
        }
        
        questions = fallback_questions.get(category, fallback_questions['technical'])
        return random.choice(questions)


def generate_interview_questions(resume_data, job_role=None, job_description=None, 
                                  num_questions=10):
    """Generate a full set of interview questions with category balance"""
    
    # Calculate questions per category based on percentages
    category_counts = {
        'technical': int(num_questions * 0.4),
        'project': int(num_questions * 0.25),
        'role': int(num_questions * 0.20),
        'behavioral': int(num_questions * 0.15)
    }
    
    # Ensure we have at least 1 of each and totals match
    total = sum(category_counts.values())
    if total < num_questions:
        category_counts['technical'] += num_questions - total
    
    questions = []
    previous_questions = []
    
    # Generate questions for each category
    for category, count in category_counts.items():
        for i in range(count):
            # Increase difficulty as we progress
            if i == 0:
                difficulty = 'easy'
            elif i < count - 1:
                difficulty = 'medium'
            else:
                difficulty = 'hard'
            
            q = generate_question(
                resume_data, job_role, job_description,
                category, difficulty, previous_questions
            )
            
            questions.append({
                'question': q,
                'category': category,
                'difficulty': difficulty,
                'question_number': len(questions) + 1
            })
            previous_questions.append(q)
    
    # Shuffle to mix categories
    random.shuffle(questions)
    
    # Renumber after shuffle
    for i, q in enumerate(questions):
        q['question_number'] = i + 1
    
    return questions


def create_session(resume_data, job_role=None, job_description=None, 
                   mode='chat', num_questions=10):
    """Create a new interview session"""
    
    # Generate questions
    questions = generate_interview_questions(
        resume_data, job_role, job_description, num_questions
    )
    
    session = {
        'mode': mode,
        'job_role': job_role or 'Software Engineer',
        'job_description': job_description,
        'total_questions': len(questions),
        'current_question_index': 0,
        'questions': questions,
        'answers': [],
        'scores': [],
        'status': 'in_progress',
        'greeting': generate_greeting(job_role, mode, len(questions))
    }
    
    return session


def generate_greeting(job_role, mode, num_questions):
    """Generate interview greeting message"""
    mode_text = "voice" if mode == "voice" else "text-based"
    
    greeting = f"""Welcome to your mock interview for the {job_role or 'Software Engineer'} position!

I'll be conducting a {mode_text} interview with you today. Here's what to expect:

• Total Questions: {num_questions}
• Categories: Technical (40%), Project-based (25%), Role-specific (20%), Behavioral (15%)
• Evaluation: You'll receive detailed feedback after the interview

Take your time to answer each question thoroughly. When you're ready, I'll begin with the first question.

Are you ready to start?"""
    
    return greeting


def get_next_question(session):
    """Get the next question in the session"""
    index = session['current_question_index']
    
    if index >= len(session['questions']):
        return None
    
    question_data = session['questions'][index]
    return question_data


def get_adaptive_follow_up(session, answer, difficulty_adjustment=0):
    """Generate adaptive follow-up based on answer quality"""
    
    current_q = session['questions'][session['current_question_index'] - 1]
    
    prompt = f"""Based on this interview answer, generate a brief follow-up question or acknowledgment.

Question: {current_q['question']}
Answer: {answer}

If the answer was good, acknowledge it briefly and optionally ask for more detail.
If the answer was incomplete, ask a clarifying question.
If the answer was off-topic, gently redirect.

Keep response under 2 sentences. Be professional."""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "Thank you for your answer. Let's move on to the next question."
