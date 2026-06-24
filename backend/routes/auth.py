"""
Authentication Routes
Handles parent login via phone OTP and teacher login via email/password.
"""

from flask import Blueprint, request, jsonify, current_app
from backend.models import db, Parent, Teacher
from backend.utils.auth_utils import generate_otp, verify_otp
import jwt
from datetime import datetime, timedelta
from functools import wraps

auth_bp = Blueprint('auth', __name__)


def create_token(payload: dict) -> str:
    payload['exp'] = datetime.utcnow() + timedelta(hours=8)
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': 'Token missing'}), 401
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            request.current_user = data
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated


# ─── Parent Auth ──────────────────────────────

@auth_bp.route('/parent/request-otp', methods=['POST'])
def request_otp():
    """
    Send OTP to parent phone.
    Body: {'phone': '9876543210', 'language': 'te'}
    """
    data  = request.get_json()
    phone = data.get('phone', '').strip()
    if not phone:
        return jsonify({'error': 'Phone number required'}), 400

    # Upsert parent
    parent = Parent.query.filter_by(phone=phone).first()
    if not parent:
        parent = Parent(
            phone=phone,
            name=data.get('name', 'Parent'),
            preferred_language=data.get('language', 'te'),
        )
        db.session.add(parent)
        db.session.commit()

    otp = generate_otp(phone)

    # TODO: Integrate with SMS gateway (Twilio / MSG91)
    print(f"[DEV] OTP for {phone}: {otp}")

    return jsonify({'message': f'OTP sent to {phone}', 'dev_otp': otp})


@auth_bp.route('/parent/verify-otp', methods=['POST'])
def verify_parent_otp():
    """
    Verify OTP and return JWT token.
    Body: {'phone': '...', 'otp': '123456'}
    """
    data  = request.get_json()
    phone = data.get('phone', '').strip()
    otp   = data.get('otp', '').strip()

    if not phone or not otp:
        return jsonify({'error': 'Phone and OTP required'}), 400

    result = verify_otp(phone, otp)
    if not result['valid']:
        return jsonify({'error': result['reason']}), 401

    parent = Parent.query.filter_by(phone=phone).first()
    if not parent:
        return jsonify({'error': 'Parent not found'}), 404

    token = create_token({'parent_id': parent.id, 'role': 'parent'})
    return jsonify({
        'token': token,
        'parent': parent.to_dict(),
    })


# ─── Teacher Auth ──────────────────────────────

@auth_bp.route('/teacher/login', methods=['POST'])
def teacher_login():
    """
    Teacher login with email and password.
    Body: {'email': '...', 'password': '...'}
    """
    data     = request.get_json()
    email    = data.get('email', '').strip()
    password = data.get('password', '')

    teacher = Teacher.query.filter_by(email=email).first()
    if not teacher or not teacher.check_password(password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = create_token({'teacher_id': teacher.id, 'role': 'teacher'})
    return jsonify({'token': token, 'teacher': teacher.to_dict()})


@auth_bp.route('/teacher/register', methods=['POST'])
def teacher_register():
    data = request.get_json()
    if Teacher.query.filter_by(email=data.get('email')).first():
        return jsonify({'error': 'Email already registered'}), 409

    teacher = Teacher(
        name=data['name'],
        email=data['email'],
        subject=data.get('subject', ''),
        school_id=data.get('school_id'),
    )
    teacher.set_password(data['password'])
    db.session.add(teacher)
    db.session.commit()
    return jsonify({'message': 'Teacher registered', 'teacher': teacher.to_dict()}), 201
