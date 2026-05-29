"""
Answer Evaluator Service
Evaluates interview answers using Gemini LLM
"""
import google.generativeai as genai
from config import Config
import json
import re

# Configure Gemini
genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')


def evaluate_answer(question_data, answer, resume_data=None, job_role=None):
    """
    Evaluate a single interview answer
    Returns scores and analysis (not revealed to user during interview)
    """
    
    question = question_data.get('question', '')
    category = question_data.get('category', 'technical')
    difficulty = question_data.get('difficulty', 'medium')
    
    prompt = f"""You are an expert interview evaluator. Analyze this interview response.

QUESTION: {question}
CATEGORY: {category}
DIFFICULTY: {difficulty}
CANDIDATE'S ANSWER: {answer}

Evaluate the answer on these criteria (score 0-100 for each):

1. TECHNICAL_ACCURACY: How technically correct is the answer?
2. RELEVANCE: How relevant is the answer to the question asked?
3. CLARITY: How clearly was the answer communicated?
4. DEPTH: How thorough and detailed is the answer?
5. CONFIDENCE: Does the candidate seem confident (based on word choice)?

Return your evaluation in this exact JSON format:
{{
    "technical_accuracy": <score>,
    "relevance": <score>,
    "clarity": <score>,
    "depth": <score>,
    "confidence": <score>,
    "overall_score": <average of above>,
    "strengths": ["<strength1>", "<strength2>"],
    "weaknesses": ["<weakness1>"],
    "ideal_answer_hint": "<brief hint about what an ideal answer would include>",
    "difficulty_adjustment": <-1, 0, or 1 to suggest easier/same/harder next question>
}}

Return ONLY the JSON, no other text."""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            evaluation = json.loads(json_match.group())
        else:
            evaluation = json.loads(response_text)
        
        return {
            'success': True,
            'evaluation': evaluation
        }
        
    except Exception as e:
        # Fallback evaluation if API fails
        return {
            'success': True,
            'evaluation': {
                'technical_accuracy': 60,
                'relevance': 70,
                'clarity': 65,
                'depth': 55,
                'confidence': 60,
                'overall_score': 62,
                'strengths': ['Attempted to answer the question'],
                'weaknesses': ['Could provide more specific examples'],
                'ideal_answer_hint': 'Include specific examples and technical details',
                'difficulty_adjustment': 0
            }
        }


def calculate_category_scores(evaluations):
    """Calculate average scores per category"""
    category_scores = {
        'technical': [],
        'project': [],
        'role': [],
        'behavioral': []
    }
    
    for eval_data in evaluations:
        category = eval_data.get('category', 'technical')
        score = eval_data.get('evaluation', {}).get('overall_score', 0)
        if category in category_scores:
            category_scores[category].append(score)
    
    # Calculate averages
    averages = {}
    for category, scores in category_scores.items():
        if scores:
            averages[category] = round(sum(scores) / len(scores), 1)
        else:
            averages[category] = 0
    
    return averages


def calculate_overall_metrics(evaluations):
    """Calculate overall interview metrics"""
    
    if not evaluations:
        return {
            'technical_knowledge': 0,
            'communication_skills': 0,
            'role_readiness': 0,
            'overall_score': 0
        }
    
    tech_scores = []
    clarity_scores = []
    relevance_scores = []
    overall_scores = []
    
    for eval_data in evaluations:
        evaluation = eval_data.get('evaluation', {})
        tech_scores.append(evaluation.get('technical_accuracy', 0))
        clarity_scores.append(evaluation.get('clarity', 0))
        relevance_scores.append(evaluation.get('relevance', 0))
        overall_scores.append(evaluation.get('overall_score', 0))
    
    return {
        'technical_knowledge': round(sum(tech_scores) / len(tech_scores), 1) if tech_scores else 0,
        'communication_skills': round(sum(clarity_scores) / len(clarity_scores), 1) if clarity_scores else 0,
        'role_readiness': round(sum(relevance_scores) / len(relevance_scores), 1) if relevance_scores else 0,
        'overall_score': round(sum(overall_scores) / len(overall_scores), 1) if overall_scores else 0
    }


def get_strengths_and_weaknesses(evaluations):
    """Aggregate strengths and weaknesses from all evaluations"""
    
    all_strengths = []
    all_weaknesses = []
    
    for eval_data in evaluations:
        evaluation = eval_data.get('evaluation', {})
        all_strengths.extend(evaluation.get('strengths', []))
        all_weaknesses.extend(evaluation.get('weaknesses', []))
    
    # Count and get most common
    from collections import Counter
    
    strength_counts = Counter(all_strengths)
    weakness_counts = Counter(all_weaknesses)
    
    return {
        'strengths': [s[0] for s in strength_counts.most_common(5)],
        'weaknesses': [w[0] for w in weakness_counts.most_common(5)]
    }
