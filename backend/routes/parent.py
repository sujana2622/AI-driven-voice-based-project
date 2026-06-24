"""
Parent Routes
"""

from flask import Blueprint, request, jsonify
from backend.models import db, Parent, Student

parent_bp = Blueprint('parent', __name__)


@parent_bp.route('/<int:pid>', methods=['GET'])
def get_parent(pid):
    parent = Parent.query.get_or_404(pid)
    return jsonify(parent.to_dict())


@parent_bp.route('/<int:pid>/students', methods=['GET'])
def get_parent_students(pid):
    students = Student.query.filter_by(parent_id=pid).all()
    return jsonify([s.to_dict() for s in students])


@parent_bp.route('/<int:pid>/language', methods=['PUT'])
def update_language(pid):
    """Update parent preferred language."""
    data = request.get_json()
    lang = data.get('language', 'te')
    parent = Parent.query.get_or_404(pid)
    parent.preferred_language = lang
    db.session.commit()
    return jsonify({'message': 'Language updated', 'language': lang})


@parent_bp.route('/register', methods=['POST'])
def register_parent():
    data = request.get_json()
    phone = data.get('phone', '').strip()

    if not phone:
        return jsonify({'error': 'Phone number required'}), 400

    existing = Parent.query.filter_by(phone=phone).first()
    if existing:
        return jsonify({'error': 'Phone already registered'}), 409

    parent = Parent(
        name=data.get('name', 'Parent'),
        phone=phone,
        preferred_language=data.get('language', 'te'),
    )
    db.session.add(parent)
    db.session.commit()
    return jsonify({'message': 'Registered', 'parent': parent.to_dict()}), 201
