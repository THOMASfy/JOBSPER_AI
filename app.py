from flask import Flask, request, jsonify, render_template, send_file, session
from flask_cors import CORS
import os
import json
from werkzeug.utils import secure_filename

# Import your custom modules
from resume_parser import ResumeParser
from resume_generator import ResumeGenerator
from llm import analyze_resume, chat_with_ai  # Import chat function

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

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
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
def download_file(filename):
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/api/chat', methods=['POST'])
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

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)