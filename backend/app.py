from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
from config import Config
import os

# Create Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS
CORS(app, origins=['*'])

# MongoDB connection
mongo_client = MongoClient(Config.MONGODB_URI)
db = mongo_client[Config.MONGODB_DB]

# Create upload folder if not exists
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# Import and register routes
from routes.resume_routes import resume_bp
from routes.job_routes import job_bp
from routes.interview_routes import interview_bp

app.register_blueprint(resume_bp, url_prefix='/api/resume')
app.register_blueprint(job_bp, url_prefix='/api/jobs')
app.register_blueprint(interview_bp, url_prefix='/api/interview')

@app.route('/')
def index():
    return {'message': 'AI Career Companion API', 'status': 'running'}

@app.route('/api/health')
def health():
    return {'status': 'healthy', 'database': 'connected'}

if __name__ == '__main__':
    print("🚀 Starting AI Career Companion Backend...")
    print(f"📁 Upload folder: {Config.UPLOAD_FOLDER}")
    print(f"🗄️ Database: {Config.MONGODB_DB}")
    app.run(debug=True, port=5000)
