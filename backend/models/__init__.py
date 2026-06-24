"""
Database Models
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class School(db.Model):
    __tablename__ = 'schools'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(200), nullable=False)
    address    = db.Column(db.Text)
    phone      = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    students = db.relationship('Student', backref='school', lazy=True)
    teachers = db.relationship('Teacher', backref='school', lazy=True)


class Teacher(db.Model):
    __tablename__ = 'teachers'

    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    subject      = db.Column(db.String(100))
    school_id    = db.Column(db.Integer, db.ForeignKey('schools.id'))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'email': self.email, 'subject': self.subject}


class Parent(db.Model):
    __tablename__ = 'parents'

    id                 = db.Column(db.Integer, primary_key=True)
    name               = db.Column(db.String(100), nullable=False)
    phone              = db.Column(db.String(20), unique=True, nullable=False)
    preferred_language = db.Column(db.String(10), default='te')   # Telugu default
    voice_profile      = db.Column(db.Text)                        # Base64 voice print
    is_verified        = db.Column(db.Boolean, default=False)
    created_at         = db.Column(db.DateTime, default=datetime.utcnow)

    students = db.relationship('Student', backref='parent', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'preferred_language': self.preferred_language,
        }


class Student(db.Model):
    __tablename__ = 'students'

    id           = db.Column(db.Integer, primary_key=True)
    student_id   = db.Column(db.String(20), unique=True, nullable=False)
    name         = db.Column(db.String(100), nullable=False)
    class_name   = db.Column(db.String(20))
    section      = db.Column(db.String(5))
    roll_number  = db.Column(db.String(20))
    parent_id    = db.Column(db.Integer, db.ForeignKey('parents.id'))
    school_id    = db.Column(db.Integer, db.ForeignKey('schools.id'))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    attendance = db.relationship('Attendance', backref='student', lazy=True)
    marks      = db.relationship('Marks',      backref='student', lazy=True)
    homework   = db.relationship('Homework',   backref='student', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'class_name': self.class_name,
            'section': self.section,
            'roll_number': self.roll_number,
        }


class Attendance(db.Model):
    __tablename__ = 'attendance'

    id         = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date       = db.Column(db.Date, nullable=False)
    status     = db.Column(db.String(10), nullable=False)   # 'present' | 'absent' | 'late'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'date': self.date.isoformat(),
            'status': self.status,
        }


class Marks(db.Model):
    __tablename__ = 'marks'

    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject     = db.Column(db.String(100), nullable=False)
    exam_type   = db.Column(db.String(50))      # 'unit_test' | 'midterm' | 'final'
    marks       = db.Column(db.Float)
    max_marks   = db.Column(db.Float, default=100)
    exam_date   = db.Column(db.Date)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'subject': self.subject,
            'exam_type': self.exam_type,
            'marks': self.marks,
            'max_marks': self.max_marks,
            'exam_date': self.exam_date.isoformat() if self.exam_date else None,
        }


class Homework(db.Model):
    __tablename__ = 'homework'

    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject     = db.Column(db.String(100))
    description = db.Column(db.Text)
    due_date    = db.Column(db.Date)
    is_submitted = db.Column(db.Boolean, default=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'subject': self.subject,
            'description': self.description,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'is_submitted': self.is_submitted,
        }


class Announcement(db.Model):
    __tablename__ = 'announcements'

    id         = db.Column(db.Integer, primary_key=True)
    school_id  = db.Column(db.Integer, db.ForeignKey('schools.id'))
    title      = db.Column(db.String(200))
    message    = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'title': self.title,
            'message': self.message,
            'created_at': self.created_at.isoformat(),
        }


class VoiceInteractionLog(db.Model):
    __tablename__ = 'voice_interaction_logs'

    id              = db.Column(db.Integer, primary_key=True)
    parent_id       = db.Column(db.Integer, db.ForeignKey('parents.id'))
    query_text      = db.Column(db.Text)
    detected_intent = db.Column(db.String(100))
    response_text   = db.Column(db.Text)
    language        = db.Column(db.String(10))
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
