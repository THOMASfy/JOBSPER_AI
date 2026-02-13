from flask import Flask, request, jsonify, render_template, send_file, session, redirect, url_for
from flask_cors import CORS
import os
import json
from werkzeug.utils import secure_filename
from functools import wraps

# Import your custom modules
from resume_parser import ResumeParser
from resume_generator import ResumeGenerator
from llm import analyze_resume, chat_with_ai, generate_interview_question  # Import chat function
from ats_matcher import ATSMatcher

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secret key for session management
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    """Login API endpoint"""
    try:
        data = request.get_json()
        firstName = data.get('firstName', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        
        if not firstName or not email or not phone:
            return jsonify({'error': 'Please fill in all fields'}), 400
        
        # Simple email format validation
        if '@' not in email or '.' not in email:
            return jsonify({'error': 'Please enter a valid email address'}), 400
        
        # Store user information in session
        session['user'] = {
            'firstName': firstName,
            'email': email,
            'phone': phone
        }
        
        return jsonify({
            'success': True,
            'message': 'Login successful'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_file():
    # Check for file
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    # Get Job Description from the frontend
    job_desp = request.form.get('job_description', '')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Parse resume to get structured data
            parser = ResumeParser()
            resume_data = parser.parse(filepath)
            resume_text = parser.text  # Get raw text from parser
            
            # Call LLM function for Analysis
            # Convert resume_data (dict) to a string so Perplexity can read it
            analysis_text = analyze_resume(json.dumps(resume_data), job_desp)
            
            # Generate the document template
            generator = ResumeGenerator()
            output_path = generator.generate(resume_data, filename)
            
            # Store resume data in session for chat functionality
            session['resume_data'] = resume_data
            session['resume_text'] = resume_text  # Store raw text for better context
            
            # Return everything back to the HTML
            return jsonify({
                'success': True,
                'resume_data': resume_data,
                'llm_analysis': analysis_text,
                'output_file': os.path.basename(output_path)
            }), 200

        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/download/<filename>')
@login_required
def download_file(filename):
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    """AI chat API endpoint"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        conversation_history = data.get('history', [])
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get stored resume data from session
        resume_data = session.get('resume_data', None)
        resume_text = session.get('resume_text', '')
        
        # Call chat function with resume context
        response = chat_with_ai(message, conversation_history, resume_data, resume_text)
        
        return jsonify({
            'success': True,
            'response': response
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user')
@login_required
def get_user():
    """Get current user info"""
    user = session.get('user', None)
    if user:
        return jsonify({
            'success': True,
            'user': user
        }), 200
    return jsonify({'error': 'User not found'}), 404

@app.route('/api/interview/question', methods=['POST'])
@login_required
def generate_question():
    """Redirect to LeetCode interview practice page"""
    try:
        data = request.get_json()
        language = data.get('language', '').strip()
        difficulty = data.get('difficulty', 'medium').strip()
        
        if not language:
            return jsonify({'error': 'Please select a programming language'}), 400
        
        # Return LeetCode interview practice page URL
        leetcode_url = 'https://leetcode.com/interview/'
        
        return jsonify({
            'success': True,
            'redirect_url': leetcode_url
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ats/match', methods=['POST'])
@login_required
def ats_match():
    """ATS Job Matching Score API endpoint"""
    try:
        resume_data = None
        
        # Check if file is uploaded
        if 'file' in request.files:
            file = request.files['file']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Parse resume
                parser = ResumeParser()
                resume_data = parser.parse(filepath)
        
        # If no file, try to get resume data from session
        if not resume_data:
            resume_data = session.get('resume_data', None)
            if not resume_data:
                return jsonify({'error': 'Please upload a resume first or use the Resume Optimizer feature'}), 400
        
        # Get job description
        if request.is_json:
            data = request.get_json()
            job_description = data.get('job_description', '').strip()
        else:
            job_description = request.form.get('job_description', '').strip()
        
        if not job_description:
            return jsonify({'error': 'Please provide a job description'}), 400
        
        # Calculate ATS match score
        matcher = ATSMatcher()
        match_result = matcher.calculate_match_score(resume_data, job_description)
        
        return jsonify({
            'success': True,
            'match_result': match_result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)