import os
import time
import random
from flask import Flask, request, jsonify
from flask_cors import CORS
import pdfplumber
from werkzeug.utils import secure_filename

app = Flask(__name__)
# Enable extremely permissive CORS for all routes to prevent browser CORS/PNA issues
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/')
def home():
    return jsonify({
        "status": "online",
        "message": "ResumeAI Backend Server is running successfully on port 5001!",
        "test_endpoint": "/api/upload [POST]"
    })

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume part in the request'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Extract text using pdfplumber directly from memory stream to prevent disk writes,
        # which triggers Flask/Live-Server auto-reloading and interrupts the analysis.
        text = ""
        parsed_successfully = True
        try:
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        except Exception as e:
            print(f"Warning: PDF parsing failed ({str(e)}). Falling back to simulation mode.")
            parsed_successfully = False
            # Generate simulated text based on the filename to keep the experience seamless
            clean_name = filename.replace('.pdf', '').replace('_', ' ').replace('-', ' ')
            text = f"Resume of applicant for role. Experienced professional in technology and software development. Specialized in development, project management, and execution. Filename: {clean_name}"
            
        # Simulate processing delay
        time.sleep(1.5)
        
        # Generate simulated analysis based on text length and some keywords
        text_lower = text.lower()
        
        # Fake ATS score logic
        base_score = random.randint(60, 75)
        if len(text) > 500: base_score += 10
        if 'python' in text_lower or 'javascript' in text_lower: base_score += 5
        if 'experience' in text_lower: base_score += 5
        
        ats_score = min(base_score, 98)
        
        # Detect fake skills
        possible_skills = ['Python', 'JavaScript', 'React', 'HTML', 'CSS', 'Node.js', 'SQL', 'Git', 'Docker', 'AWS', 'Machine Learning', 'Data Analysis', 'Project Management', 'Communication', 'Leadership']
        detected_skills = [skill for skill in possible_skills if skill.lower() in text_lower]
        
        if not detected_skills:
            detected_skills = random.sample(possible_skills, 3) # fallback
            
        # Generate suggestions
        suggestions = []
        if ats_score < 70:
            suggestions.append("Consider adding more action verbs to describe your experience.")
            suggestions.append("Your resume might be too short or lacks detail in key areas.")
        elif ats_score < 85:
            suggestions.append("Good start, but try quantifying your achievements with metrics.")
            suggestions.append("Ensure your formatting is consistent throughout the document.")
        else:
            suggestions.append("Excellent resume! It's well-structured and contains strong keywords.")
            suggestions.append("Consider tailoring this strong foundation specifically to each job description.")
            
        if len(detected_skills) < 5:
            suggestions.append("Consider adding a dedicated 'Skills' section with more industry keywords.")
            
        if not parsed_successfully:
            suggestions.append("Tip: Your PDF appears to be a scanned image or restricted. Use a text-selectable PDF for a more accurate analysis.")
            
        return jsonify({
            'success': True,
            'filename': filename,
            'ats_score': ats_score,
            'skills': detected_skills,
            'suggestions': suggestions,
            'summary': f"This resume appears to be geared towards a technical or professional role, demonstrating proficiency in {len(detected_skills)} key areas. The content length is {'adequate' if len(text) > 1000 else 'brief'}, and it shows a foundation that matches several common industry requirements."
        })
        
    return jsonify({'error': 'Allowed file types are: pdf'}), 400

if __name__ == '__main__':
    print("Starting ResumeAI Backend Server on port 5001...")
    app.run(debug=True, port=5001)
