"""audio.cpp as built by tools/build_native.py: loaded, typed, and with our patch in.

Copyright 2026 Subtitld contributors
SPDX-License-Identifier: Apache-2.0

Needs build/assets/audiocpp/ (run tools/build_native.py first). The tests
marked `weights` also need the model: EXPRESSIVE_SPEECH_TEST_MODEL names the GGUF file
(local runs only, 5.1 GB).
"""

from __future__ import annotations

import os
import time
from array import array
from pathlib import Path

import pytest

from expressive_speech_addon import audio, engine

MODEL = (os.environ.get('EXPRESSIVE_SPEECH_TEST_MODEL') or '').strip()
needs_model = pytest.mark.skipif(not MODEL, reason='EXPRESSIVE_SPEECH_TEST_MODEL is not set')


def test_the_library_is_ours():
    engine.load_library()  # fails without audiocpp_session_set_step_callback
    assert engine.runtime_version().startswith('audio.cpp 0.9.9 (C ABI 0.')
    assert 'higgs_audio_tts' in engine.families()


def test_a_missing_library_is_reported(monkeypatch, tmp_path):
    monkeypatch.setattr(engine, '_lib', None)
    monkeypatch.setenv('EXPRESSIVE_SPEECH_AUDIOCPP_DIR', str(tmp_path))
    with pytest.raises(engine.EngineError, match='missing'):
        engine.load_library()


def test_a_model_that_is_not_there_fails_cleanly(tmp_path):
    with pytest.raises(engine.EngineError):
        engine.load(tmp_path / 'nothing.gguf', threads=1)


def test_threads():
    assert engine.default_threads() >= 1
    cpus = engine.performance_cpus()
    assert cpus == sorted(cpus)


@pytest.fixture(scope='module')
def loaded():
    model = engine.load(Path(MODEL))
    yield model
    engine.close(model)


@pytest.mark.weights
@needs_model
def test_speaks_steps_and_stops(loaded, tmp_path):
    steps = []
    samples, rate = engine.synthesize(loaded, 'We leave at dawn.', seed=3, on_step=steps.append)
    assert rate == 24000 and len(samples) / rate > 0.5
    assert steps[:3] == [1, 2, 3]  # the first frame comes with the prompt
    assert len(steps) == pytest.approx(len(samples) / rate * engine.FRAMES_PER_SECOND, rel=0.25)

    reference = tmp_path / 'voice.wav'
    audio.write_wav(reference, samples, rate)

    def stop(index):
        if index == 5:
            raise engine.Cancelled()

    started = time.monotonic()
    with pytest.raises(engine.Cancelled):
        engine.synthesize(loaded, 'A long line that is stopped after a few frames, well before its end.',
                          reference=str(reference), reference_text='We leave at dawn.', on_step=stop)
    assert time.monotonic() - started < 60

    samples, rate = engine.synthesize(loaded, 'Still here.', reference=str(reference),
                                      reference_text='We leave at dawn.')
    assert len(samples) / rate > 0.3
    samples, rate = engine.synthesize(loaded, 'No transcript.', reference=str(reference))
    assert len(samples) / rate > 0.3


class _Library:
    """Just enough of audio.cpp's C API to see what a reference becomes."""

    def __init__(self):
        self.clip, self.options = None, {}

    def __getattr__(self, name):
        return lambda *args: engine.OK

    def audiocpp_request_set_voice_audio(self, request, samples, frames, rate, channels):
        self.clip = (len(samples), frames, rate, channels)
        return engine.OK

    def audiocpp_request_set_option(self, request, key, value):
        self.options[key.decode()] = value.decode()
        return engine.OK

    def audiocpp_session_run(self, session, request, result):
        return engine.ERR_CANCELLED

    def audiocpp_last_error(self):
        return b''


@pytest.mark.parametrize('seconds, kept, transcript', [(12, 12, True), (20, 8, False)])
def test_a_reference_past_the_limit_is_cut_and_loses_its_transcript(tmp_path, seconds, kept, transcript):
    path = tmp_path / 'long.wav'
    audio.write_wav(path, array('f', [0.1]) * (16000 * seconds), 16000)
    lib = _Library()
    model = engine.Loaded(lib=lib, registry=None, model=None, session=None, threads=1)
    with pytest.raises(engine.Cancelled):
        engine.synthesize(model, 'Hi', reference=str(path), reference_text='words')
    assert lib.clip == (16000 * kept, 16000 * kept, 16000, 1)
    assert ('reference_text' in lib.options) is transcript
