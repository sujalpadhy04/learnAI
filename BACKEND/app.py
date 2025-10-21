from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import os
import uuid

from config import Config
from database import db, init_db
from models import User, QuizAttempt, Certificate, Subject, Question, OTP
from email_service import email_service  # ✅ Use email service
from certificate_generator import certificate_generator

app = Flask(__name__)
app.config.from_object(Config)

# ... rest of your app.py code remains the same

# Initialize extensions
CORS(app)
jwt = JWTManager(app)

# Initialize database
init_db(app)

# Utility functions
def get_user_progress(user_id, subject, course):
    """Get user's quiz progress for a subject"""
    attempts = QuizAttempt.query.filter_by(
        user_id=user_id, 
        subject=subject, 
        course=course
    ).order_by(QuizAttempt.attempt_number.desc()).all()
    
    if not attempts:
        return {
            'attempts': 0,
            'best_score': 0,
            'earned_certificate': False
        }
    
    best_score = max(attempt.score for attempt in attempts)
    earned_certificate = any(attempt.score >= 80 for attempt in attempts)
    
    return {
        'attempts': len(attempts),
        'best_score': best_score,
        'earned_certificate': earned_certificate
    }

# Authentication Routes - UPDATED FOR EMAIL OTP
@app.route('/api/auth/send-otp', methods=['POST'])
def send_otp():
    """Send OTP to email"""
    try:
        data = request.get_json()
        email = data.get('email')  # Changed from phone to email
        
        if not email:
            return jsonify({'error': 'Email address is required'}), 400
        
        success, message = email_service.send_otp(email)  # Use email service
        
        if success:
            return jsonify({'message': message}), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/verify-otp', methods=['POST'])
def verify_otp():
    """Verify OTP and register user"""
    try:
        data = request.get_json()
        email = data.get('email')  # Changed from phone to email
        otp_code = data.get('otp_code')
        full_name = data.get('full_name')
        password = data.get('password')
        
        if not all([email, otp_code, full_name, password]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Verify OTP
        success, message = email_service.verify_otp(email, otp_code)  # Use email service
        
        if not success:
            return jsonify({'error': message}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user (phone is now optional)
        user = User(
            full_name=full_name,
            email=email,
            is_verified=True
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Generate access token
        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(days=30)
        )
        
        return jsonify({
            'message': 'Registration successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'full_name': user.full_name,
                'email': user.email
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login with email and password"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        if not user.is_verified:
            return jsonify({'error': 'Please verify your account first'}), 401
        
        # Generate access token
        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(days=30)
        )
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'full_name': user.full_name,
                'email': user.email,
                'phone': user.phone
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# User Routes
@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': {
                'id': user.id,
                'full_name': user.full_name,
                'email': user.email,
                'phone': user.phone,
                'created_at': user.created_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Subject Routes
@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get all subjects by category"""
    try:
        category = request.args.get('category', '10th')
        subjects = Subject.query.filter_by(category=category).all()
        
        return jsonify({
            'subjects': [subject.to_dict() for subject in subjects]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/subjects/<category>/<subject_name>/progress', methods=['GET'])
@jwt_required()
def get_subject_progress(category, subject_name):
    """Get user's progress for a specific subject"""
    try:
        user_id = get_jwt_identity()
        progress = get_user_progress(user_id, subject_name, category)
        
        return jsonify({
            'subject': subject_name,
            'category': category,
            'progress': progress
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Quiz Routes
@app.route('/api/quiz/questions/<subject>', methods=['GET'])
@jwt_required()
def get_quiz_questions(subject):
    """Get quiz questions for a subject"""
    try:
        limit = request.args.get('limit', 10, type=int)
        questions = Question.query.filter_by(subject=subject).limit(limit).all()
        
        if not questions:
            return jsonify({'error': 'No questions found for this subject'}), 404
        
        # Return questions without correct answers for security
        quiz_questions = []
        for q in questions:
            question_data = {
                'id': q.id,
                'question_text': q.question_text,
                'options': q.options,
                'difficulty': q.difficulty
            }
            quiz_questions.append(question_data)
        
        return jsonify({
            'subject': subject,
            'questions': quiz_questions,
            'total_questions': len(quiz_questions)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/quiz/submit', methods=['POST'])
@jwt_required()
def submit_quiz():
    """Submit quiz answers and get results"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        subject = data.get('subject')
        course = data.get('course')
        answers = data.get('answers', {})
        time_taken = data.get('time_taken', 0)
        
        if not subject or not course:
            return jsonify({'error': 'Subject and course are required'}), 400
        
        # Get questions and calculate score
        questions = Question.query.filter_by(subject=subject).all()
        correct_answers = 0
        total_questions = len(questions)
        
        results = []
        for question in questions:
            user_answer = answers.get(str(question.id))
            is_correct = user_answer == question.correct_answer
            
            if is_correct:
                correct_answers += 1
            
            results.append({
                'question_id': question.id,
                'question_text': question.question_text,
                'user_answer': user_answer,
                'correct_answer': question.correct_answer,
                'is_correct': is_correct,
                'explanation': question.explanation
            })
        
        score = round((correct_answers / total_questions) * 100, 2)
        
        # Get attempt number
        previous_attempts = QuizAttempt.query.filter_by(
            user_id=user_id, 
            subject=subject, 
            course=course
        ).count()
        attempt_number = previous_attempts + 1
        
        # Save quiz attempt
        quiz_attempt = QuizAttempt(
            user_id=user_id,
            subject=subject,
            course=course,
            score=score,
            total_questions=total_questions,
            correct_answers=correct_answers,
            time_taken=time_taken,
            attempt_number=attempt_number
        )
        db.session.add(quiz_attempt)
        db.session.commit()
        
        return jsonify({
            'score': score,
            'correct_answers': correct_answers,
            'total_questions': total_questions,
            'attempt_number': attempt_number,
            'results': results,
            'passed': score >= 80
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Certificate Routes
@app.route('/api/certificates/generate', methods=['POST'])
@jwt_required()
def generate_certificate():
    """Generate certificate for passed quiz"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        subject = data.get('subject')
        course = data.get('course')
        student_name = data.get('student_name')
        
        if not all([subject, course, student_name]):
            return jsonify({'error': 'Subject, course, and student name are required'}), 400
        
        # Get the latest quiz attempt
        latest_attempt = QuizAttempt.query.filter_by(
            user_id=user_id,
            subject=subject,
            course=course
        ).order_by(QuizAttempt.completed_at.desc()).first()
        
        if not latest_attempt:
            return jsonify({'error': 'No quiz attempts found'}), 404
        
        if latest_attempt.score < 80:
            return jsonify({'error': 'Score must be 80% or higher to generate certificate'}), 400
        
        # Check if certificate already exists
        existing_certificate = Certificate.query.filter_by(
            user_id=user_id,
            subject=subject,
            course=course
        ).first()
        
        if existing_certificate:
            return jsonify({
                'message': 'Certificate already exists',
                'certificate': existing_certificate.to_dict()
            }), 200
        
        # Generate certificate
        certificate_id = f"CERT-{uuid.uuid4().hex[:12].upper()}"
        
        certificate_data = {
            'certificate_id': certificate_id,
            'student_name': student_name,
            'subject': subject,
            'course': course,
            'score': latest_attempt.score,
            'issued_date': datetime.now().strftime('%B %d, %Y')
        }
        
        # Generate PDF certificate
        file_path = certificate_generator.generate_certificate(certificate_data)
        
        # Save certificate to database
        certificate = Certificate(
            user_id=user_id,
            certificate_id=certificate_id,
            subject=subject,
            course=course,
            score=latest_attempt.score,
            student_name=student_name,
            file_path=file_path
        )
        db.session.add(certificate)
        db.session.commit()
        
        return jsonify({
            'message': 'Certificate generated successfully',
            'certificate': certificate.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/certificates/download/<certificate_id>', methods=['GET'])
@jwt_required()
def download_certificate(certificate_id):
    """Download certificate PDF"""
    try:
        user_id = get_jwt_identity()
        
        certificate = Certificate.query.filter_by(
            certificate_id=certificate_id,
            user_id=user_id
        ).first()
        
        if not certificate:
            return jsonify({'error': 'Certificate not found'}), 404
        
        if not certificate.file_path or not os.path.exists(certificate.file_path):
            return jsonify({'error': 'Certificate file not found'}), 404
        
        return send_file(
            certificate.file_path,
            as_attachment=True,
            download_name=f"certificate_{certificate_id}.pdf",
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/certificates', methods=['GET'])
@jwt_required()
def get_user_certificates():
    """Get all certificates for user"""
    try:
        user_id = get_jwt_identity()
        certificates = Certificate.query.filter_by(user_id=user_id).order_by(Certificate.issued_date.desc()).all()
        
        return jsonify({
            'certificates': [cert.to_dict() for cert in certificates]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Progress Routes
@app.route('/api/user/progress', methods=['GET'])
@jwt_required()
def get_user_progress_overview():
    """Get user's overall progress"""
    try:
        user_id = get_jwt_identity()
        
        # Get all quiz attempts
        attempts = QuizAttempt.query.filter_by(user_id=user_id).all()
        certificates = Certificate.query.filter_by(user_id=user_id).all()
        
        total_quizzes = len(set((a.subject, a.course) for a in attempts))
        total_certificates = len(certificates)
        average_score = sum(a.score for a in attempts) / len(attempts) if attempts else 0
        
        return jsonify({
            'total_quizzes': total_quizzes,
            'total_certificates': total_certificates,
            'average_score': round(average_score, 2),
            'total_attempts': len(attempts)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Health check
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Server is running'})

if __name__ == '__main__':
    app.run(debug=True)