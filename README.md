# AI Career Companion 🎯

AI-powered resume analyzer, job recommender, and mock interview preparation tool.

## Features

### 📄 Resume Analyzer (ATS Optimization)
- PDF resume parsing with skill extraction
- ATS compatibility scoring (0-100)
- Keyword matching with job descriptions
- Improvement suggestions

### 💼 Job Recommendations
- AI-powered job matching
- Skill gap analysis
- Match scoring with reasoning

### 🎤 Mock Interview Bot
- Resume-based question generation
- Chat and Voice modes
- Adaptive difficulty
- Comprehensive feedback report

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, Flask |
| NLP | spaCy, NLTK |
| AI/LLM | Google Gemini API |
| Resume Processing | pdfplumber |
| Database | MongoDB |
| Voice | Web Speech API, gTTS |
| Frontend | HTML, CSS, JavaScript |

## Project Structure

```
AI_Career_Companion/
├── backend/
│   ├── app.py              # Flask application
│   ├── config.py           # Configuration
│   ├── requirements.txt    # Python dependencies
│   ├── routes/             # API endpoints
│   ├── services/           # Business logic
│   ├── models/             # Database models
│   └── data/               # Sample job data
├── frontend/
│   ├── index.html          # Main page
│   ├── css/styles.css      # Styling
│   └── js/                 # JavaScript modules
└── README.md
```

## Setup Instructions

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
```

### 2. Configure Environment

Edit `backend/.env` with your settings:
```
GEMINI_API_KEY=your_api_key_here
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DB=ai_career_companion
```

### 3. Start MongoDB

Ensure MongoDB is running locally on port 27017.

### 4. Run Backend

```bash
cd backend
python app.py
```

Backend runs at: http://localhost:5000

### 5. Run Frontend

Open `frontend/index.html` in a browser, or use a local server:

```bash
cd frontend
python -m http.server 8080
```

Frontend runs at: http://localhost:8080

## API Endpoints

### Resume
- `POST /api/resume/upload` - Upload and analyze resume
- `GET /api/resume/<id>` - Get resume data
- `GET /api/resume/<id>/analysis` - Get ATS analysis

### Jobs
- `GET /api/jobs/all` - List all jobs
- `POST /api/jobs/recommend` - Get recommendations

### Interview
- `POST /api/interview/start` - Start interview session
- `POST /api/interview/<id>/answer` - Submit answer
- `GET /api/interview/<id>/feedback` - Get feedback

## Usage

1. **Upload Resume**: Go to Resume Analyzer, upload your PDF resume
2. **View Analysis**: See ATS score, extracted skills, and suggestions
3. **Get Job Matches**: View recommended jobs based on your profile
4. **Practice Interview**: Start a mock interview (chat or voice mode)
5. **Get Feedback**: Receive detailed performance analysis

## License

MIT License
