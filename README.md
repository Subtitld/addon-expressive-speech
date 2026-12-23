# Expressive Speech add-on for Subtitld

Text-to-speech for [Subtitld](https://subtitld.org) dubbing in more than 100
languages at 24 kHz, in the speaker's own voice cloned from the video, or in
one of eight preset voices.

**Built with Higgs TTS 3 licensed from Boson AI USA, Inc.** The add-on is
derived from Higgs TTS 3, licensed from Boson AI USA, Inc. Boson AI does not
endorse it.

## Before you use it: the model's licence

The add-on is Apache-2.0, but the model it downloads is not open source. The
[Boson Higgs TTS 3 Research and Non-Commercial License](THIRD_PARTY_LICENSES/models/Boson-Higgs-TTS-3-LICENSE.txt)
says, in short (the licence itself is what counts):

- Research and non-commercial use is free.
- Digital creators may publish, and earn from, videos, podcasts and posts made
  with it when they credit it, for example in the video's description: "This
  audio was created with Boson AI's Higgs Audio —
  https://www.boson.ai/higgs-audio".
- Other commercial use needs a separate licence from Boson AI.
- Cloning a real person's voice needs that person's explicit consent.

## Voices

- **Speaker's own voice (cloned from the video).** Subtitld cuts a clip of the
  speaker from the video and sends it with the subtitle text spoken in it. The
  text makes the clone closer, but is not required.
- **Preset voices**: English woman 1 and 2, English man 1 and 2, a Spanish
  woman and man, a Mandarin woman and man. Each is a short clip the model made
  itself from a fixed sentence and seed (`tools/make_presets.py`), cloned by
  every line, so the voice stays the same through a video. No person was
  recorded for them.

The model reads the language from the text. Its model card lists the languages.

## Expression

The model understands tags written in the text, such as
`<|emotion:elation|>`, `<|style:whispering|>` or `<|prosody:pause|>`. The add-on
passes them on. The full list is in the model's
[prompting guide](https://huggingface.co/bosonai/higgs-tts-3-4b/blob/main/PROMPTING.md).

## What it needs

- **Disk:** about 5.4 GB. The model, 5.1 GB, downloads from Hugging Face on
  the first synthesis, at a pinned revision, checked by sha256, into
  Subtitld's model cache. An interrupted download resumes. `HF_ENDPOINT`
  points it at a mirror; `EXPRESSIVE_SPEECH_MODEL_DIR` at a folder that already
  holds the file.
- **Memory:** about 8 GB free; 5.1 GB for the model, and more for a moment while
  it studies a reference clip.
- **Time:** 4 to 10 seconds for each second of speech on GitHub's 4-CPU
  Linux machines; the first line of each new voice takes longest.

After the download nothing leaves the machine.

## Settings

| Setting | Default | |
|---|---|---|
| Expressiveness (temperature) | 0.8 | higher is livelier, lower is steadier |
| Top-p | 0.8 | share of the likeliest sounds kept |
| Top-k | 30 | how many of the likeliest sounds are considered |
| CPU threads | 0 | the performance cores on a CPU that has efficiency cores too, else one per core |
| Fallback reference clip / transcript | | for the cloned voice when Subtitld has no clip to send |

## How it runs the model

Speech is made by [audio.cpp](https://github.com/0xShug0/audio.cpp)
(Apache-2.0), a C++ runtime on ggml, called through its C API with ctypes.
`tools/build_native.py` builds v0.9.9 from source with only this model in, and
applies `tools/patches/audiocpp-step-callback.patch`: a callback before each
generated audio frame, so a line reports progress and can be cancelled halfway.
On an Apple Silicon Mac it runs on the GPU (Metal) once a test line in a
separate process has shown that works; `EXPRESSIVE_SPEECH_DEVICE=cpu` or
`metal` skips the test. The add-on needs only Python's standard library.

## Building

Linux, in an AlmaLinux 8 container (needs Docker), for glibc 2.28 and newer:

```bash
tools/build_linux.sh                      # audio.cpp, tests, the bundle, the archive
tools/test_archive.sh almalinux:8         # the archive, installed as Subtitld does
```

`EXPRESSIVE_SPEECH_TEST_MODELS_DIR` (a folder holding
`expressive-speech/Higgs-Audio-v3-TTS-4B-GGUF/`, or an empty one to download into)
also has the archive speak and cancel for real. `EXPRESSIVE_SPEECH_TEST_MODEL`,
the GGUF file, does the same for the engine tests from source.

The release workflow builds, proves and publishes all four platforms on a tag
`v<version>` matching `manifest.json`; a manual run can build only some
(`targets`). Haiku has no PyInstaller, so there the add-on runs on HaikuPorts'
Python 3.14; the workflow builds its archive in a Haiku virtual machine, with
the same two commands as on a Haiku computer:

```bash
python3.14 tools/build_native.py
python3.14 tools/build_haiku.py
```

## Licence

The add-on and audio.cpp are Apache-2.0; ggml, cJSON, libyaml, utf8proc and
llama.cpp's tokenizer, compiled in, are MIT. The model and the preset voices
it made are under Boson AI's licence above. Each archive carries
`THIRD_PARTY_LICENSES/` with all of them.

Voice cloning makes speech that sounds like a real person. Clone voices you
have the right to use, and say that a dub is synthetic where it matters.
