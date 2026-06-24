"""
Add this quick route to voice.py
Handles quick-action buttons (no audio file needed, just intent + text)
"""

# Add this inside voice_bp in voice.py

from flask import Blueprint, request, jsonify
# (already imported in voice.py — this file shows the addition)

QUICK_ROUTE = '''
@voice_bp.route('/quick', methods=['POST'])
def quick_voice():
    """
    Quick intent handler — no audio needed.
    Body JSON: {parent_id, intent, language, query_text}
    """
    data       = request.get_json()
    parent_id  = data.get('parent_id')
    intent     = data.get('intent', 'general_info')
    language   = data.get('language', 'te')
    query_text = data.get('query_text', '')

    parent = Parent.query.get(parent_id)
    if not parent:
        return jsonify({'error': 'Parent not found'}), 404

    student = Student.query.filter_by(parent_id=parent_id).first()
    if not student:
        msg = "No student registered under your account."
        tts = text_to_speech(msg, language)
        return jsonify({'response_text': msg, 'audio_base64': tts.get('audio_base64','')})

    student_data = {'student_name': student.name}

    if intent == 'attendance':
        records       = Attendance.query.filter_by(student_id=student.id).all()
        total_days    = len(records)
        present_days  = sum(1 for r in records if r.status == 'present')
        student_data.update({'present_days': present_days, 'total_days': total_days})

    elif intent == 'marks':
        mark = Marks.query.filter_by(student_id=student.id)\\
                    .order_by(Marks.exam_date.desc()).first()
        if mark:
            student_data.update({'subject': mark.subject, 'marks': mark.marks,
                                  'max_marks': mark.max_marks})

    elif intent == 'homework':
        hw_list = Homework.query.filter_by(student_id=student.id, is_submitted=False).all()
        student_data['homework'] = [h.to_dict() for h in hw_list]

    elif intent == 'announcement':
        if student.school_id:
            anns = Announcement.query.filter_by(school_id=student.school_id)\\
                        .order_by(Announcement.created_at.desc()).limit(3).all()
            student_data['announcements'] = [a.to_dict() for a in anns]

    response_text = build_voice_response(intent, student_data, language)
    tts_result    = text_to_speech(response_text, language)

    # Log
    log = VoiceInteractionLog(
        parent_id=parent_id,
        query_text=query_text,
        detected_intent=intent,
        response_text=response_text,
        language=language,
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({
        'success': True,
        'intent': intent,
        'response_text': response_text,
        'audio_base64': tts_result.get('audio_base64', ''),
    })
'''
