import os
import json
import logging
from flask import Flask, render_template, request

# Import custom core services
from core.resume_parser import extract_text_from_pdf
from core.matching import match_skills

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
# Restrict file uploads to 5MB maximum
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

# Data Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

def load_json_file(filename: str):
    """Safely loads a JSON configuration database."""
    filepath = os.path.join(DATA_DIR, filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load data file {filename}: {str(e)}")
        return {}

# Load static dictionaries at startup
ROLES = load_json_file('roles.json')
ROADMAP_WEEKS = load_json_file('roadmap_weeks.json')
COURSES = load_json_file('courses.json')
CERTIFICATIONS = load_json_file('certifications.json')

@app.route('/', methods=['GET'])
def index():
    """Renders the landing page containing input selectors and job roles."""
    return render_template('index.html', roles=ROLES)

@app.route('/analyze', methods=['POST'])
def analyze():
    """Handles skill parsing, similarity evaluation, and roadmap packaging."""
    job_role = request.form.get('job_role')
    
    # 1. Validation check for selected job role
    if not job_role or job_role not in ROLES:
        return render_template('index.html', roles=ROLES, error="Please select a valid target job role.")
    
    required_skills = ROLES[job_role]["required_skills"]
    user_skills_text = ""
    
    # Determine which input channel the user selected
    # Text input mode
    if 'skills_text' in request.form and request.form.get('skills_text').strip():
        user_skills_text = request.form.get('skills_text')
    
    # Resume PDF file mode
    elif 'resume_file' in request.files:
        uploaded_file = request.files['resume_file']
        
        # Verify file is indeed selected and is a PDF
        if uploaded_file.filename == '':
            return render_template('index.html', roles=ROLES, error="No PDF resume file was selected. Please select a file.")
            
        if not uploaded_file.filename.lower().endswith('.pdf'):
            return render_template('index.html', roles=ROLES, error="Invalid file format. Please upload a PDF resume file.")
            
        try:
            user_skills_text = extract_text_from_pdf(uploaded_file)
        except ValueError as ve:
            logger.warning(f"Validation failure during PDF text extraction: {str(ve)}")
            return render_template('index.html', roles=ROLES, error=str(ve))
        except Exception as e:
            logger.error(f"Uncaught exception during PDF extraction: {str(e)}")
            return render_template('index.html', roles=ROLES, error="Failed to read the PDF file. It might be corrupted or scanned.")
    
    # Double check that we have extracted some skills text to analyze
    if not user_skills_text.strip():
        return render_template('index.html', roles=ROLES, error="Could not detect any skills input. Please write your skills or upload a valid resume.")
        
    # 2. Run matching pipeline
    try:
        results = match_skills(user_skills_text, required_skills, threshold=0.15)
    except Exception as e:
        logger.error(f"ML Skill Matching Pipeline failed: {str(e)}")
        return render_template('index.html', roles=ROLES, error="Error processing skills matching algorithms.")

    matched_skills = results["matched"]
    missing_skills = results["missing"]
    match_percentage = results["match_percentage"]
    scores = results["scores"]

    # 3. Assemble chronological learning roadmap
    roadmap_steps = []
    total_weeks = 0
    
    for skill in missing_skills:
        # Fetch expected duration for this specific skill, default to 2 weeks
        duration = ROADMAP_WEEKS.get(skill, 2)
        start_week = total_weeks + 1
        end_week = total_weeks + duration
        
        roadmap_steps.append({
            "skill": skill,
            "start_week": start_week,
            "end_week": end_week,
            "duration": duration
        })
        total_weeks = end_week

    # 4. Fetch specific course recommendations for missing skills
    recommended_courses = {}
    for skill in missing_skills:
        # Match each missing skill with the 3 pre-configured courses
        recommended_courses[skill] = COURSES.get(skill, [])

    # 5. Fetch certification suggestions for the target role
    role_certifications = CERTIFICATIONS.get(job_role, [])

    return render_template(
        'results.html',
        job_role=job_role,
        match_percentage=match_percentage,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        scores=scores,
        roadmap_steps=roadmap_steps,
        total_weeks=total_weeks,
        recommended_courses=recommended_courses,
        certifications=role_certifications
    )

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handles file uploads exceeding the 5MB file-size constraint."""
    return render_template('index.html', roles=ROLES, error="File size limit exceeded. The uploaded resume PDF must be under 5MB."), 413

if __name__ == '__main__':
    # Start on localhost:5000 in debug mode for developer convenience
    app.run(host='127.0.0.1', port=5000, debug=True)
