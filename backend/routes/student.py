"""
Student Data Routes (Teacher-facing CRUD)
"""

from flask import Blueprint, request, jsonify
from backend.models import db, Student, Attendance, Marks, Homework, Announcement
from datetime import date

student_bp = Blueprint('student', __name__)


# ─── Students ──────────────────────────────────

@student_bp.route('/', methods=['GET'])
def list_students():
    students = Student.query.all()
    return jsonify([s.to_dict() for s in students])


@student_bp.route('/<int:sid>', methods=['GET'])
def get_student(sid):
    s = Student.query.get_or_404(sid)
    return jsonify(s.to_dict())


@student_bp.route('/', methods=['POST'])
def create_student():
    data = request.get_json()
    s = Student(
        student_id  = data['student_id'],
        name        = data['name'],
        class_name  = data.get('class_name'),
        section     = data.get('section'),
        roll_number = data.get('roll_number'),
        parent_id   = data.get('parent_id'),
        school_id   = data.get('school_id'),
    )
    db.session.add(s)
    db.session.commit()
    return jsonify(s.to_dict()), 201


# ─── Attendance ──────────────────────────────────

@student_bp.route('/<int:sid>/attendance', methods=['GET'])
def get_attendance(sid):
    records = Attendance.query.filter_by(student_id=sid).all()
    total   = len(records)
    present = sum(1 for r in records if r.status == 'present')
    return jsonify({
        'total_days': total,
        'present_days': present,
        'absent_days': total - present,
        'percentage': round(present / total * 100, 1) if total else 0,
        'records': [r.to_dict() for r in records[-30:]],  # last 30 days
    })


@student_bp.route('/<int:sid>/attendance', methods=['POST'])
def mark_attendance(sid):
    data = request.get_json()
    record = Attendance(
        student_id = sid,
        date       = date.fromisoformat(data['date']),
        status     = data['status'],
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({'message': 'Attendance marked'}), 201


# ─── Marks ──────────────────────────────────────

@student_bp.route('/<int:sid>/marks', methods=['GET'])
def get_marks(sid):
    records = Marks.query.filter_by(student_id=sid).all()
    return jsonify([r.to_dict() for r in records])


@student_bp.route('/<int:sid>/marks', methods=['POST'])
def add_marks(sid):
    data = request.get_json()
    m = Marks(
        student_id = sid,
        subject    = data['subject'],
        exam_type  = data.get('exam_type', 'unit_test'),
        marks      = data['marks'],
        max_marks  = data.get('max_marks', 100),
        exam_date  = date.fromisoformat(data['exam_date']) if data.get('exam_date') else None,
    )
    db.session.add(m)
    db.session.commit()
    return jsonify({'message': 'Marks added'}), 201


# ─── Homework ────────────────────────────────────

@student_bp.route('/<int:sid>/homework', methods=['GET'])
def get_homework(sid):
    records = Homework.query.filter_by(student_id=sid, is_submitted=False).all()
    return jsonify([r.to_dict() for r in records])


@student_bp.route('/<int:sid>/homework', methods=['POST'])
def add_homework(sid):
    data = request.get_json()
    hw = Homework(
        student_id  = sid,
        subject     = data['subject'],
        description = data.get('description', ''),
        due_date    = date.fromisoformat(data['due_date']) if data.get('due_date') else None,
    )
    db.session.add(hw)
    db.session.commit()
    return jsonify({'message': 'Homework added'}), 201


# ─── Announcements ───────────────────────────────

@student_bp.route('/announcements/<int:school_id>', methods=['GET'])
def get_announcements(school_id):
    records = Announcement.query.filter_by(school_id=school_id)\
                .order_by(Announcement.created_at.desc()).limit(10).all()
    return jsonify([r.to_dict() for r in records])


@student_bp.route('/announcements', methods=['POST'])
def add_announcement():
    data = request.get_json()
    ann = Announcement(
        school_id = data['school_id'],
        title     = data['title'],
        message   = data['message'],
    )
    db.session.add(ann)
    db.session.commit()
    return jsonify({'message': 'Announcement added'}), 201
