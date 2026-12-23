"""The preset voices shipped in expressive_speech_addon/presets/.

Copyright 2026 Subtitld contributors
SPDX-License-Identifier: Apache-2.0
"""

from __future__ import annotations

import json

from expressive_speech_addon import audio, voices


def test_every_preset_has_its_clip_and_words():
    data = json.loads((voices.PRESETS_DIR / 'presets.json').read_text(encoding='utf-8'))
    assert len(data['presets']) == 8
    for preset in data['presets']:
        clip = audio.read_wav(voices.PRESETS_DIR / preset['clip'])
        assert clip.rate == 24000 and clip.channels == 1
        assert 3.0 < clip.frames / clip.rate < 12.0, preset['id']
        assert preset['text'].strip() and preset['language'] in voices.LANGUAGES
        assert voices.BY_ID[preset['id']].text == preset['text']


def test_english_has_two_women_and_two_men_the_others_one_each():
    for language, each in (('en', 2), ('es', 1), ('zh', 1)):
        names = [v.display_name for v in voices.VOICES if v.language == language]
        assert sum('woman' in n for n in names) == each and sum(' man' in n for n in names) == each, language
