#!/usr/bin/env python3
"""Make the preset voices in expressive_speech_addon/presets/ with Higgs TTS 3 itself.

Copyright 2026 Subtitld contributors
SPDX-License-Identifier: Apache-2.0

Without a reference clip Higgs speaks in a voice of its own, a different one
for each seed. Each preset is one such voice: a fixed sentence in its
language, spoken with a fixed seed, kept as a clip with its exact words, so
that every line can clone it. The seeds (of 36 English, 6 Spanish and 6
Mandarin ones tried) were chosen by measurement, not by ear: median pitch
(f0_hz) for women, men and a spread between them, and speech recognition
hearing the sentence as written.

The clips were made once, on a GitHub Linux runner, and committed:

    python tools/build_native.py
    python tools/make_presets.py MODEL.gguf

Running it again writes the same clips only on the same kind of processor.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from expressive_speech_addon import audio, engine  # noqa: E402

SENTENCES = {
    'en': 'Good morning. Today we have a long road ahead of us, so it would be wise to set off early, '
          'before the rain begins.',
    'es': 'Buenos días. Hoy tenemos un largo camino por delante, así que sería mejor salir temprano, '
          'antes de que empiece a llover.',
    'zh': '早上好。今天我们还有很长的路要走，所以最好早点出发，趁着还没下雨。',
}
# (id, display name, language, seed, median f0 in Hz as measured)
PRESETS = (
    ('expressive-en-woman-1', 'English woman 1', 'en', 8, 231),
    ('expressive-en-woman-2', 'English woman 2', 'en', 4, 195),
    ('expressive-en-man-1', 'English man 1', 'en', 31, 121),
    ('expressive-en-man-2', 'English man 2', 'en', 11, 133),
    ('expressive-es-woman-1', 'Spanish woman 1', 'es', 5, 220),
    ('expressive-es-man-1', 'Spanish man 1', 'es', 6, 117),
    ('expressive-zh-woman-1', 'Mandarin woman 1', 'zh', 1, 254),
    ('expressive-zh-man-1', 'Mandarin man 1', 'zh', 2, 138),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('model')
    args = parser.parse_args()
    out = ROOT / 'expressive_speech_addon' / 'presets'
    out.mkdir(parents=True, exist_ok=True)
    loaded = engine.load(Path(args.model))
    entries = []
    try:
        for voice_id, name, language, seed, f0 in PRESETS:
            samples, rate = engine.synthesize(loaded, SENTENCES[language], seed=seed)
            clip = voice_id.removeprefix('expressive-') + '.wav'
            seconds = audio.write_wav(out / clip, samples, rate)
            entries.append({'id': voice_id, 'display_name': name, 'language': language, 'clip': clip,
                            'text': SENTENCES[language], 'seed': seed, 'f0_hz': f0})
            print(f'{voice_id}: {seconds:.1f} s')
    finally:
        engine.close(loaded)
    (out / 'presets.json').write_text(json.dumps({
        'model': f'{engine.MODEL_REPO}@{engine.MODEL_REVISION}/{engine.MODEL_FILES[0][0]}',
        'presets': entries}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
