"""
bhashini.py — Bhashini Translation Stub
=========================================
Bhashini (Govt of India language stack) integration placeholder.
Stubbed as "Bhashini-ready" — never stake a demo moment on Kannada ASR.
"""
from __future__ import annotations


def translate_to_kannada(text: str) -> str:
    """Stub: In production, calls Bhashini NMT API."""
    return text  # passthrough — Gemini handles Kannada text natively


def translate_from_kannada(text: str) -> str:
    """Stub: In production, calls Bhashini NMT API."""
    return text


def speech_to_text_kannada(audio_bytes: bytes) -> str:
    """Stub: In production, calls Bhashini ASR API."""
    return "[Bhashini ASR not connected — use text input]"
