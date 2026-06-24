"""
Voice API Routes — Full Version
Handles: audio upload → STT → intent → data fetch → TTS response
Also includes /quick for button-triggered queries (no audio)
"""

from flask import Blueprint, request, jsonify
from backend.models import (
    db, Parent, Student, Attendance, Marks,
    Homework, Announcement, VoiceInteractionLog
)
from backend.utils.speech_utils import (
    transcribe_audio, classify_intent, extract_entities,
    text_to_speech, build_voice_response
)

voice_bp = Blueprint('voice', __name__)

LANG_TO_BCP47 = {
    'te': 'te-IN', 'hi': 'hi-IN', 'ta': 'ta-IN',
    'kn': 'kn-IN', 'ml': 'ml-IN', 'en': 'en-US',
}


# ─── /process  (audio file → full pipeline) ──────────────────────────────────

@voice_bp.route('/process', methods=['POST'])
def process_voice():
    """
    Main voice endpoint.
    Form-data: audio_file, parent_id (int), language (2-letter code)
    """
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio_file']
    parent_id  = request.form.get('parent_id', type=int)
    language   = request.form.get('language', 'te')

    if not parent_id:
        return jsonify({'error': 'parent_id required'}), 400

    parent = Parent.query.get(parent_id)
    if not parent:
        return jsonify({'error': 'Parent not found'}), 404

    # 1. Speech-to-Text
    audio_bytes = audio_file.read()
    bcp47_lang  = LANG_TO_BCP47.get(language, 'te-IN')
    stt_result  = transcribe_audio(audio_bytes, language=bcp47_lang)

    if not stt_result['success']:
        error_msg = _localized_error(language)
        tts = text_to_speech(error_msg, language)
        return jsonify({
            'success': False,
            'transcribed_text': '',
            'intent': 'unknown',
            'response_text': error_msg,
            'audio_base64': tts.get('audio_base64', ''),
        })

    transcribed_text = stt_result['text']

    # 2. Intent + entities
    intent   = classify_intent(transcribed_text)
    entities = extract_entities(transcribed_text)

    # 3. Fetch data
    student = Student.query.filter_by(parent_id=parent_id).first()
    if not student:
        msg = "No student is registered under your account."
        tts = text_to_speech(msg, language)
        return jsonify({
            'success': False,
            'transcribed_text': transcribed_text,
            'intent': intent,
            'response_text': msg,
            'audio_base64': tts.get('audio_base64', ''),
        })

    student_data = _fetch_student_data(student, intent, entities)

    # 4. Build response & TTS
    response_text = build_voice_response(intent, student_data, language)
    tts_result    = text_to_speech(response_text, language)

    # 5. Log
    _log_interaction(parent_id, transcribed_text, intent, response_text, language)

    return jsonify({
        'success': True,
        'transcribed_text': transcribed_text,
        'intent': intent,
        'entities': entities,
        'response_text': response_text,
        'audio_base64': tts_result.get('audio_base64', ''),
        'student': student.to_dict(),
    })


# ─── /quick  (button-triggered, no audio) ────────────────────────────────────

@voice_bp.route('/quick', methods=['POST'])
def quick_voice():
    """
    Quick intent handler for dashboard/button queries.
    Body JSON: {parent_id, intent, language, query_text}
    """
    data       = request.get_json() or {}
    parent_id  = data.get('parent_id')
    intent     = data.get('intent', 'general_info')
    language   = data.get('language', 'te')
    query_text = data.get('query_text', '')

    if not parent_id:
        return jsonify({'error': 'parent_id required'}), 400

    parent = Parent.query.get(parent_id)
    if not parent:
        return jsonify({'error': 'Parent not found'}), 404

    student = Student.query.filter_by(parent_id=parent_id).first()
    if not student:
        msg = "No student registered under your account."
        tts = text_to_speech(msg, language)
        return jsonify({
            'response_text': msg,
            'audio_base64': tts.get('audio_base64', ''),
        })

    student_data  = _fetch_student_data(student, intent, {})
    response_text = build_voice_response(intent, student_data, language)
    tts_result    = text_to_speech(response_text, language)

    _log_interaction(parent_id, query_text, intent, response_text, language)

    return jsonify({
        'success': True,
        'intent': intent,
        'response_text': response_text,
        'audio_base64': tts_result.get('audio_base64', ''),
    })


# ─── /tts  (text to speech only) ─────────────────────────────────────────────

@voice_bp.route('/tts', methods=['POST'])
def tts_only():
    """Body: {'text': str, 'language': str}"""
    data     = request.get_json() or {}
    text     = data.get('text', '')
    language = data.get('language', 'te')
    if not text:
        return jsonify({'error': 'text is required'}), 400
    return jsonify(text_to_speech(text, language))


# ─── /languages ──────────────────────────────────────────────────────────────

@voice_bp.route('/languages', methods=['GET'])
def list_languages():
    return jsonify({'languages': [
        {'code': 'te', 'name': 'Telugu',    'bcp47': 'te-IN'},
        {'code': 'hi', 'name': 'Hindi',     'bcp47': 'hi-IN'},
        {'code': 'ta', 'name': 'Tamil',     'bcp47': 'ta-IN'},
        {'code': 'kn', 'name': 'Kannada',   'bcp47': 'kn-IN'},
        {'code': 'ml', 'name': 'Malayalam', 'bcp47': 'ml-IN'},
        {'code': 'en', 'name': 'English',   'bcp47': 'en-US'},
    ]})


# ─── Internal Helpers ─────────────────────────────────────────────────────────

def _fetch_student_data(student, intent: str, entities: dict) -> dict:
    data = {'student_name': student.name}

    if intent == 'attendance':
        records      = Attendance.query.filter_by(student_id=student.id).all()
        total_days   = len(records)
        present_days = sum(1 for r in records if r.status == 'present')
        data.update({'present_days': present_days, 'total_days': total_days})

    elif intent == 'marks':
        subject = entities.get('subject')
        q = Marks.query.filter_by(student_id=student.id)
        if subject:
            q = q.filter(Marks.subject.ilike(f'%{subject}%'))
        mark = q.order_by(Marks.exam_date.desc()).first()
        if mark:
            data.update({'subject': mark.subject, 'marks': mark.marks,
                         'max_marks': mark.max_marks})

    elif intent == 'homework':
        hw_list = Homework.query.filter_by(
            student_id=student.id, is_submitted=False).all()
        data['homework'] = [h.to_dict() for h in hw_list]

    elif intent == 'announcement':
        if student.school_id:
            anns = Announcement.query.filter_by(school_id=student.school_id)\
                        .order_by(Announcement.created_at.desc()).limit(3).all()
            data['announcements'] = [a.to_dict() for a in anns]

    return data


def _log_interaction(parent_id, query_text, intent, response_text, language):
    try:
        log = VoiceInteractionLog(
            parent_id=parent_id,
            query_text=query_text,
            detected_intent=intent,
            response_text=response_text,
            language=language,
        )
        db.session.add(log)
        db.session.commit()
    except Exception:
        db.session.rollback()


def _localized_error(language: str) -> str:
    msgs = {
        'te': 'అర్థం కాలేదు, దయచేసి మళ్ళీ మాట్లాడండి.',
        'hi': 'समझ नहीं आया, कृपया फिर से बोलें।',
        'ta': 'புரியவில்லை, மீண்டும் பேசவும்.',
        'en': 'Sorry, could not understand. Please speak again.',
    }
    return msgs.get(language, msgs['en'])
