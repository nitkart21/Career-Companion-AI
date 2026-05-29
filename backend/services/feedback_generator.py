"""
Feedback Generator Service
Generates comprehensive interview feedback report
"""
import google.generativeai as genai
from config import Config
from services.answer_evaluator import (
    calculate_category_scores, 
    calculate_overall_metrics,
    get_strengths_and_weaknesses
)

# Configure Gemini
genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')


def generate_improvement_roadmap(evaluations, resume_data, job_role):
    """Generate personalized improvement roadmap using LLM"""
    
    # Get aggregated data
    metrics = calculate_overall_metrics(evaluations)
    sw = get_strengths_and_weaknesses(evaluations)
    category_scores = calculate_category_scores(evaluations)
    
    prompt = f"""Based on this interview performance, create a concise improvement roadmap.

INTERVIEW SCORES:
- Technical Knowledge: {metrics['technical_knowledge']}/100
- Communication Skills: {metrics['communication_skills']}/100
- Role Readiness: {metrics['role_readiness']}/100
- Overall: {metrics['overall_score']}/100

CATEGORY BREAKDOWN:
- Technical Questions: {category_scores.get('technical', 0)}/100
- Project Questions: {category_scores.get('project', 0)}/100
- Role Questions: {category_scores.get('role', 0)}/100
- Behavioral Questions: {category_scores.get('behavioral', 0)}/100

IDENTIFIED STRENGTHS: {', '.join(sw['strengths'][:3])}
IDENTIFIED WEAKNESSES: {', '.join(sw['weaknesses'][:3])}

TARGET ROLE: {job_role or 'Software Engineer'}

Generate a personalized improvement roadmap with:
1. TOP 3 SKILLS TO IMPROVE (specific, actionable)
2. TOPICS TO STUDY (based on weak areas)
3. RESUME SUGGESTIONS (if applicable)
4. INTERVIEW PRACTICE TIPS (2-3 specific tips)

Keep each section brief and actionable. Total response under 300 words."""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return generate_fallback_roadmap(metrics, sw, category_scores)


def generate_fallback_roadmap(metrics, sw, category_scores):
    """Generate fallback roadmap if LLM fails"""
    
    roadmap = "## Improvement Roadmap\n\n"
    
    # Skills to improve
    roadmap += "### Skills to Improve\n"
    if metrics['technical_knowledge'] < 70:
        roadmap += "- Strengthen core technical concepts and practice coding problems\n"
    if metrics['communication_skills'] < 70:
        roadmap += "- Practice articulating technical concepts clearly\n"
    if metrics['role_readiness'] < 70:
        roadmap += "- Research the role requirements and align your experience\n"
    
    # Topics to study
    roadmap += "\n### Topics to Study\n"
    weak_categories = [cat for cat, score in category_scores.items() if score < 60]
    for cat in weak_categories[:3]:
        if cat == 'technical':
            roadmap += "- Data structures, algorithms, and system design\n"
        elif cat == 'project':
            roadmap += "- Prepare detailed project stories using STAR method\n"
        elif cat == 'behavioral':
            roadmap += "- Practice behavioral questions and leadership examples\n"
    
    # Interview tips
    roadmap += "\n### Interview Practice Tips\n"
    roadmap += "- Practice speaking your answers out loud\n"
    roadmap += "- Use specific examples and metrics in your answers\n"
    roadmap += "- Prepare 3-5 stories that showcase your skills\n"
    
    return roadmap


def generate_question_feedback(question, answer, evaluation):
    """Generate feedback for a single question-answer pair"""
    
    return {
        'question': question,
        'your_answer': answer,
        'score': evaluation.get('overall_score', 0),
        'feedback': {
            'strengths': evaluation.get('strengths', []),
            'areas_for_improvement': evaluation.get('weaknesses', []),
            'ideal_answer_hint': evaluation.get('ideal_answer_hint', '')
        }
    }


def generate_full_feedback(session_data, evaluations, resume_data):
    """Generate complete interview feedback report"""
    
    job_role = session_data.get('job_role', 'Software Engineer')
    questions = session_data.get('questions', [])
    answers = session_data.get('answers', [])
    
    # Calculate overall metrics
    metrics = calculate_overall_metrics(evaluations)
    category_scores = calculate_category_scores(evaluations)
    sw = get_strengths_and_weaknesses(evaluations)
    
    # Generate improvement roadmap
    roadmap = generate_improvement_roadmap(evaluations, resume_data, job_role)
    
    # Generate per-question feedback
    question_feedback = []
    for i, (q_data, a) in enumerate(zip(questions, answers)):
        if i < len(evaluations):
            q_feedback = generate_question_feedback(
                q_data['question'],
                a,
                evaluations[i].get('evaluation', {})
            )
            question_feedback.append(q_feedback)
    
    # Compile full feedback report
    feedback_report = {
        'summary': {
            'job_role': job_role,
            'total_questions': len(questions),
            'questions_answered': len(answers),
            'interview_completed': len(answers) == len(questions)
        },
        'scores': {
            'technical_knowledge': metrics['technical_knowledge'],
            'communication_skills': metrics['communication_skills'],
            'role_readiness': metrics['role_readiness'],
            'overall_score': metrics['overall_score']
        },
        'category_breakdown': category_scores,
        'strengths': sw['strengths'],
        'weaknesses': sw['weaknesses'],
        'improvement_roadmap': roadmap,
        'question_feedback': question_feedback,
        'final_verdict': get_verdict(metrics['overall_score'])
    }
    
    return feedback_report


def get_verdict(overall_score):
    """Get final verdict based on overall score"""
    
    if overall_score >= 85:
        return {
            'status': 'Excellent',
            'message': 'Outstanding performance! You demonstrated strong knowledge and communication skills. You are well-prepared for this role.',
            'recommendation': 'Highly recommended for the position'
        }
    elif overall_score >= 70:
        return {
            'status': 'Good',
            'message': 'Good performance overall. You showed solid understanding with some areas for improvement.',
            'recommendation': 'Recommended with minor areas to improve'
        }
    elif overall_score >= 55:
        return {
            'status': 'Average',
            'message': 'Satisfactory performance. Focus on the improvement areas identified in this report.',
            'recommendation': 'Consider additional preparation before interviews'
        }
    else:
        return {
            'status': 'Needs Improvement',
            'message': 'Your interview performance indicates areas that need significant improvement. Follow the roadmap provided.',
            'recommendation': 'Recommended to practice more before real interviews'
        }
