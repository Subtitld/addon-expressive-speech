"""The voices the add-on offers, and the languages Higgs TTS 3 speaks.

Copyright 2026 Subtitld contributors
SPDX-License-Identifier: Apache-2.0

- `expressive-clone` clones the speaker from the video: the host hands over a
  clip of their speech, and its transcript when it has one. Higgs clones
  without the transcript too; with it the clone is closer.
- The presets are Higgs' own voices: each is a short clip Higgs made without
  a reference, from a fixed sentence and seed (tools/make_presets.py),
  shipped in presets/ with its sentence, and cloned by every line. Shipped,
  not made again on the user's machine: another processor rounds a little
  differently and the same seed would come out as another voice. A preset
  speaks every language; its accent is the clip's.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from expressive_speech_addon.engine import REFERENCE_SECONDS

CLONE = 'expressive-clone'
PRESETS_DIR = Path(__file__).resolve().parent / 'presets'

# Higgs TTS 3's languages, as its model card lists them (ISO 639-1 where
# there is one). It reads the language from the text and takes no language
# parameter.
LANGUAGES = (
    'af', 'ar', 'as', 'ast', 'az', 'ba', 'be', 'bg', 'bn', 'bs', 'ca', 'ceb', 'ckb', 'cs', 'cy', 'da',
    'de', 'el', 'en', 'eo', 'es', 'et', 'eu', 'fa', 'fi', 'fr', 'ga', 'gl', 'gu', 'ha', 'he', 'hi',
    'hr', 'ht', 'hu', 'hy', 'id', 'is', 'it', 'ja', 'jv', 'ka', 'kab', 'kam', 'kea', 'kk', 'kn', 'ko',
    'ky', 'la', 'lb', 'lg', 'ln', 'lt', 'luo', 'lv', 'mhr', 'mi', 'mk', 'ml', 'mn', 'mr', 'ms', 'mt',
    'ne', 'nl', 'no', 'nso', 'ny', 'oc', 'om', 'pa', 'pl', 'ps', 'pt', 'ro', 'ru', 'rw', 'sd', 'sk',
    'sl', 'sn', 'so', 'sq', 'sr', 'sv', 'sw', 'ta', 'te', 'tg', 'th', 'tl', 'tr', 'ug', 'uk', 'umb',
    'ur', 'uz', 'vi', 'xh', 'zh', 'zu',
)


@dataclass(frozen=True)
class Voice:
    id: str
    display_name: str
    language: str = '*'
    clip: str = ''        # preset clip in PRESETS_DIR; empty for the clone
    text: str = ''        # what the clip says


def _presets() -> tuple[Voice, ...]:
    data = json.loads((PRESETS_DIR / 'presets.json').read_text(encoding='utf-8'))
    return tuple(Voice(p['id'], p['display_name'], p['language'], p['clip'], p['text']) for p in data['presets'])


VOICES = (Voice(CLONE, "Speaker's own voice (cloned from the video)"),) + _presets()
BY_ID = {voice.id: voice for voice in VOICES}


def preset_path(voice: Voice) -> Path:
    return PRESETS_DIR / voice.clip


def manifest_voices() -> list[dict]:
    """The voice list as manifest.json and the hello frame carry it."""
    out = []
    for voice in VOICES:
        entry = {'id': voice.id, 'language': voice.language, 'display_name': voice.display_name}
        if voice.id == CLONE:
            entry['requires'] = ['voice_ref_audio']
            entry['ref_max_seconds'] = REFERENCE_SECONDS
        out.append(entry)
    return out
