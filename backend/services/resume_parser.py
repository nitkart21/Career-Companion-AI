"""
Resume Parser Service
Extracts text from PDF resumes using pdfplumber
"""
import pdfplumber
import re


def extract_text_from_pdf(pdf_path):
    """Extract all text from a PDF file"""
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")
    return text.strip()


def clean_text(text):
    """Clean and normalize extracted text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,;:@\-/()]+', '', text)
    return text.strip()


def extract_sections(text):
    """
    Extract common resume sections based on headers
    Returns a dictionary with section names and content
    """
    sections = {
        'contact': '',
        'summary': '',
        'experience': '',
        'education': '',
        'skills': '',
        'projects': '',
        'certifications': '',
        'other': ''
    }
    
    # Common section headers (case insensitive)
    section_patterns = {
        'summary': r'(?:summary|objective|profile|about)',
        'experience': r'(?:experience|employment|work history|professional experience)',
        'education': r'(?:education|academic|qualifications)',
        'skills': r'(?:skills|technical skills|competencies|technologies)',
        'projects': r'(?:projects|portfolio|personal projects)',
        'certifications': r'(?:certifications|certificates|licenses)'
    }
    
    # Split text into lines for processing
    lines = text.split('\n')
    current_section = 'contact'
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Check if line is a section header
        section_found = False
        for section, pattern in section_patterns.items():
            if re.search(pattern, line_lower) and len(line) < 50:
                current_section = section
                section_found = True
                break
        
        if not section_found:
            sections[current_section] += line + '\n'
    
    # Clean up sections
    for key in sections:
        sections[key] = sections[key].strip()
    
    return sections


def parse_resume(pdf_path):
    """
    Main function to parse a resume PDF
    Returns structured resume data
    """
    # Extract raw text
    raw_text = extract_text_from_pdf(pdf_path)
    
    # Clean the text
    cleaned_text = clean_text(raw_text)
    
    # Extract sections
    sections = extract_sections(raw_text)
    
    return {
        'raw_text': raw_text,
        'cleaned_text': cleaned_text,
        'sections': sections
    }
