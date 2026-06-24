"""
Voice Authentication Utility
Uses phone number + optional voice fingerprint for parent verification.
"""

import hashlib
import hmac
import base64
import os
import random
import string
from datetime import datetime, timedelta

# In-memory OTP store (use Redis in production)
_otp_store = {}

# ─────────────────────────────────────────────
# OTP-based Authentication (Primary)
# ─────────────────────────────────────────────

def generate_otp(phone: str, length: int = 6) -> str:
    """Generate a numeric OTP and store it with expiry."""
    otp = ''.join(random.choices(string.digits, k=length))
    _otp_store[phone] = {
        'otp': otp,
        'expires_at': datetime.utcnow() + timedelta(minutes=10),
        'attempts': 0,
    }
    return otp


def verify_otp(phone: str, otp: str) -> dict:
    """Verify OTP. Returns {'valid': bool, 'reason': str}."""
    record = _otp_store.get(phone)
    if not record:
        return {'valid': False, 'reason': 'No OTP requested'}

    if datetime.utcnow() > record['expires_at']:
        del _otp_store[phone]
        return {'valid': False, 'reason': 'OTP expired'}

    record['attempts'] += 1
    if record['attempts'] > 3:
        del _otp_store[phone]
        return {'valid': False, 'reason': 'Too many attempts'}

    if record['otp'] == otp:
        del _otp_store[phone]
        return {'valid': True, 'reason': 'Verified'}

    return {'valid': False, 'reason': 'Invalid OTP'}


# ─────────────────────────────────────────────
# Voice Fingerprint (Secondary / Optional)
# ─────────────────────────────────────────────

def create_voice_fingerprint(audio_bytes: bytes) -> str:
    """
    Create a simple voice fingerprint hash from audio data.
    In production, replace with a proper speaker embedding model
    (e.g. SpeechBrain ECAPA-TDNN).
    """
    # Simple hash-based fingerprint for demo purposes
    fingerprint = hashlib.sha256(audio_bytes).hexdigest()
    return fingerprint


def verify_voice_fingerprint(audio_bytes: bytes, stored_fingerprint: str,
                              threshold: float = 0.85) -> bool:
    """
    Compare voice fingerprint against stored one.
    Returns True if similarity >= threshold.

    Note: For production, use speaker similarity score from a neural model.
    """
    new_fp = create_voice_fingerprint(audio_bytes)
    # Simple check – exact match (placeholder for real similarity scoring)
    return hmac.compare_digest(new_fp, stored_fingerprint)


# ─────────────────────────────────────────────
# JWT Token Helper
# ─────────────────────────────────────────────

def generate_session_token(parent_id: int, secret: str) -> str:
    """Generate a simple base64 session token (use flask-jwt-extended in prod)."""
    payload = f"{parent_id}:{datetime.utcnow().timestamp()}"
    token = base64.urlsafe_b64encode(
        hmac.new(secret.encode(), payload.encode(), hashlib.sha256).digest()
    ).decode()
    return token
