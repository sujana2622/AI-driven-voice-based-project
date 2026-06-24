"""
Speech Recognition, NLP, and Text-to-Speech Utilities
Uses Google Speech API + gTTS + basic intent classification
"""

import os
import io
import re
import tempfile
import speech_recognition as sr
from gtts import gTTS
from googletrans import Translator
import base64

# ─────────────────────────────────────────────
# 1. Speech-to-Text
# ─────────────────────────────────────────────

def transcribe_audio(audio_data: bytes, language: str = 'te-IN') -> dict:
    """
    Convert audio bytes to text using Google Speech Recognition.

    Args:
        audio_data: Raw WAV/OGG audio bytes
        language:   BCP-47 language code  (e.g. 'te-IN', 'hi-IN', 'en-US')

    Returns:
        {'success': bool, 'text': str, 'language': str, 'confidence': float}
    """
    recognizer = sr.Recognizer()

    try:
        audio_file = io.BytesIO(audio_data)
        with sr.AudioFile(audio_file) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio, language=language)
        return {'success': True, 'text': text, 'language': language, 'confidence': 0.9}

    except sr.UnknownValueError:
        return {'success': False, 'text': '', 'error': 'Could not understand audio'}
    except sr.RequestError as e:
        return {'success': False, 'text': '', 'error': f'Speech service error: {e}'}
    except Exception as e:
        return {'success': False, 'text': '', 'error': str(e)}


# ─────────────────────────────────────────────
# 2. Intent Classification (NLP)
# ─────────────────────────────────────────────

INTENT_PATTERNS = {
    'attendance': [
        r'హాజర', r'attendance', r'present', r'absent', r'school.*came',
        r'హాజరు', r'उपस्थिति', r'வருகை', r'ഹാജർ',
    ],
    'marks': [
        r'marks', r'grade', r'score', r'result', r'exam', r'test',
        r'మార్కులు', r'పరీక్ష', r'अंक', r'परीक्षा', r'மதிப்பெண்',
    ],
    'homework': [
        r'homework', r'assignment', r'work.*home', r'home.*work',
        r'హోంవర్క్', r'గృహపాఠం', r'गृहकार्य', r'வீட்டுப்பாடம்',
    ],
    'fees': [
        r'fee', r'payment', r'due', r'pay',
        r'ఫీజు', r'शुल्क', r'கட்டணம்',
    ],
    'announcement': [
        r'announcement', r'notice', r'news', r'holiday', r'event',
        r'నోటీస్', r'సూచన', r'सूचना', r'அறிவிப்பு',
    ],
    'general_info': [
        r'info', r'detail', r'tell.*about', r'how.*doing',
        r'సమాచారం', r'వివరాలు', r'जानकारी',
    ],
}

def classify_intent(text: str) -> str:
    """
    Classify parent query intent from transcribed text.
    Returns one of: attendance | marks | homework | fees | announcement | general_info | unknown
    """
    text_lower = text.lower()
    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return intent
    return 'unknown'


def extract_entities(text: str) -> dict:
    """
    Extract entities like student name, subject, date from query text.
    Returns dict with detected entities.
    """
    entities = {}

    # Subject detection
    subjects = ['math', 'science', 'english', 'telugu', 'hindi', 'social',
                'గణితం', 'విజ్ఞానం', 'ఇంగ్లీష్', 'తెలుగు']
    for subject in subjects:
        if subject.lower() in text.lower():
            entities['subject'] = subject
            break

    # Exam type detection
    if any(w in text.lower() for w in ['midterm', 'mid', 'unit', 'final']):
        if 'mid' in text.lower():
            entities['exam_type'] = 'midterm'
        elif 'unit' in text.lower():
            entities['exam_type'] = 'unit_test'
        elif 'final' in text.lower():
            entities['exam_type'] = 'final'

    return entities


# ─────────────────────────────────────────────
# 3. Text-to-Speech
# ─────────────────────────────────────────────

LANG_CODE_MAP = {
    'te': 'te', 'hi': 'hi', 'ta': 'ta',
    'kn': 'kn', 'ml': 'ml', 'en': 'en',
}

def text_to_speech(text: str, language: str = 'te') -> dict:
    """
    Convert text to speech audio using gTTS.

    Args:
        text:     Response text to speak
        language: 2-letter language code

    Returns:
        {'success': bool, 'audio_base64': str, 'format': 'mp3'}
    """
    try:
        lang = LANG_CODE_MAP.get(language, 'te')
        tts = gTTS(text=text, lang=lang, slow=False)

        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        audio_b64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
        return {'success': True, 'audio_base64': audio_b64, 'format': 'mp3'}

    except Exception as e:
        return {'success': False, 'error': str(e)}


# ─────────────────────────────────────────────
# 4. Translation Helper
# ─────────────────────────────────────────────

translator = Translator()

def translate_text(text: str, target_language: str = 'te') -> str:
    """Translate English text to target regional language."""
    try:
        result = translator.translate(text, dest=target_language)
        return result.text
    except Exception:
        return text   # fallback to original


# ─────────────────────────────────────────────
# 5. Response Builder
# ─────────────────────────────────────────────

def build_voice_response(intent: str, data: dict, language: str = 'te') -> str:
    """
    Build a natural language response string from structured student data.
    Response is in English first, then translated to target language.
    """
    name = data.get('student_name', 'your child')

    if intent == 'attendance':
        present = data.get('present_days', 0)
        total   = data.get('total_days', 0)
        pct     = round((present / total * 100), 1) if total > 0 else 0
        response = (
            f"{name} has attended {present} out of {total} school days. "
            f"Attendance is {pct} percent."
        )

    elif intent == 'marks':
        subject = data.get('subject', 'all subjects')
        marks   = data.get('marks', 'not available')
        max_m   = data.get('max_marks', 100)
        response = f"{name} scored {marks} out of {max_m} in {subject}."

    elif intent == 'homework':
        hw_list = data.get('homework', [])
        if hw_list:
            hw_str  = ', '.join([h['subject'] for h in hw_list[:3]])
            response = f"{name} has pending homework in {hw_str}."
        else:
            response = f"{name} has no pending homework."

    elif intent == 'fees':
        due = data.get('fee_due', 0)
        if due > 0:
            response = f"There is a fee due of rupees {due} for {name}."
        else:
            response = f"All fees are paid for {name}."

    elif intent == 'announcement':
        announcements = data.get('announcements', [])
        if announcements:
            response = f"School announcement: {announcements[0]['message']}"
        else:
            response = "There are no new announcements from school."

    else:
        response = (
            f"Hello! You can ask me about {name}'s attendance, marks, "
            f"homework, fees, or school announcements."
        )

    # Translate if not English
    if language != 'en':
        response = translate_text(response, language)

    return response
