"""
AI-Driven Voice-Based Student Information System for Illiterate Parents
Main Application Entry Point - Python 3.13 Compatible
"""
import sys

try:
    import cgi
except ImportError:
    import legacy_cgi as cgi
    sys.modules['cgi'] = cgi
# -----------------------------------------

from flask import Flask, render_template
from flask_cors import CORS
from backend.config.settings import Config
from backend.models import db
from backend.routes.auth import auth_bp
from backend.routes.student import student_bp
from backend.routes.voice import voice_bp
from backend.routes.parent import parent_bp

def create_app(config_class=Config):
    # Set template and static folders correctly
    app = Flask(
        __name__,
        template_folder='frontend/templates',
        static_folder='frontend/static'
    )
    app.config.from_object(config_class)

    # Enable CORS for ALL routes to prevent "Server Error" in browser
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Extensions
    db.init_app(app)

    # Blueprints
    # Note: Using /api/auth as the prefix. 
    # If your frontend calls /api/login, make sure it's updated to /api/auth/login
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(voice_bp, url_prefix='/api/voice')
    app.register_blueprint(parent_bp, url_prefix='/api/parent')

    # Serve frontend
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/teacher-login')
    def teacher_login_page():
        return render_template('teacher_login.html')

    @app.route('/teacher-dashboard')
    def teacher_dashboard_page():
        return render_template('teacher_dashboard.html')

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    print("\n--- Starting AI Voice System ---")
    print("If you get a 'Server Error', check that your frontend")
    print("calls 'http://127.0.0.1:5000/api/auth/login' not just /api/login\n")
    
    app = create_app()
    # Debug mode helps show errors in the terminal
    app.run(debug=True, host='0.0.0.0', port=5000)