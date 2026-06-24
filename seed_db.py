"""
seed_db.py  –  Run this once to add sample data
Usage: python seed_db.py
"""

from app import create_app
from backend.models import (
    db, School, Teacher, Parent, Student,
    Attendance, Marks, Homework, Announcement
)
from datetime import date, timedelta

app = create_app()

with app.app_context():
    db.create_all()

    # ── School ──────────────────────────────────
    school = School.query.first()
    if not school:
        school = School(
            name='Sri Venkateswara High School',
            address='Hyderabad, Telangana',
            phone='9000000001',
        )
        db.session.add(school)
        db.session.flush()

    # ── Teacher ─────────────────────────────────
    if not Teacher.query.filter_by(email='srivalli@school.com').first():
        t = Teacher(name='Mrs. Srivalli', email='srivalli@school.com',
                    subject='Mathematics', school_id=school.id)
        t.set_password('teacher123')
        db.session.add(t)

    # ── Parents ─────────────────────────────────
    p1 = Parent.query.filter_by(phone='9876543210').first()
    if not p1:
        p1 = Parent(name='Ramaiah',    phone='9876543210',
                    preferred_language='te', is_verified=True)
        db.session.add(p1)

    p2 = Parent.query.filter_by(phone='9876543211').first()
    if not p2:
        p2 = Parent(name='Saraswathi', phone='9876543211',
                    preferred_language='te', is_verified=True)
        db.session.add(p2)

    db.session.flush()

    # ── Students ────────────────────────────────
    s1 = Student.query.filter_by(student_id='STU001').first()
    if not s1:
        s1 = Student(student_id='STU001', name='Arjun Ramaiah',
                     class_name='5', section='A', roll_number='01',
                     parent_id=p1.id, school_id=school.id)
        db.session.add(s1)

    s2 = Student.query.filter_by(student_id='STU002').first()
    if not s2:
        s2 = Student(student_id='STU002', name='Priya Saraswathi',
                     class_name='6', section='B', roll_number='02',
                     parent_id=p2.id, school_id=school.id)
        db.session.add(s2)

    db.session.flush()

    # ── Attendance for STU001 ───────────────────
    if not Attendance.query.filter_by(student_id=s1.id).first():
        statuses = ['present','present','absent','present','present',
                    'late','present','present','absent','present']
        for i, status in enumerate(statuses):
            att = Attendance(
                student_id=s1.id,
                date=date(2025, 1, 1) + timedelta(days=i),
                status=status,
            )
            db.session.add(att)

    # ── Marks for STU001 ────────────────────────
    if not Marks.query.filter_by(student_id=s1.id).first():
        subjects = [
            ('Mathematics', 85), ('Science', 78),
            ('English', 90), ('Telugu', 88), ('Social', 72),
        ]
        for subj, score in subjects:
            m = Marks(student_id=s1.id, subject=subj,
                      exam_type='unit_test', marks=score,
                      max_marks=100, exam_date=date(2025, 1, 10))
            db.session.add(m)

    # ── Homework for STU001 ─────────────────────
    if not Homework.query.filter_by(student_id=s1.id).first():
        hws = [
            ('Mathematics', 'Complete exercises 5.1–5.5', '2025-01-20', False),
            ('Science',     'Draw water cycle diagram',   '2025-01-18', False),
            ('English',     'Write essay on My School',   '2025-01-17', True),
        ]
        for subj, desc, due, done in hws:
            hw = Homework(student_id=s1.id, subject=subj,
                          description=desc,
                          due_date=date.fromisoformat(due),
                          is_submitted=done)
            db.session.add(hw)

    # ── Announcements ───────────────────────────
    if not Announcement.query.filter_by(school_id=school.id).first():
        anns = [
            ('Annual Day',    'Annual Day on January 26th. All students must attend.'),
            ('Exam Schedule', 'Unit tests from February 1st to February 5th.'),
            ('Holiday',       'School holiday on January 15th for Sankranti.'),
        ]
        for title, msg in anns:
            ann = Announcement(school_id=school.id, title=title, message=msg)
            db.session.add(ann)

    db.session.commit()
    print("✅ Database seeded successfully!")
    print(f"   School: {school.name}")
    print(f"   Teacher login → email: srivalli@school.com | password: teacher123")
    print(f"   Parent login  → phone: 9876543210")
    print(f"   Student: Arjun Ramaiah (Class 5-A)")
