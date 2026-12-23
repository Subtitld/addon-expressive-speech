# The model

The add-on downloads the model the first time a line is spoken; none of it is
in this archive. The eight preset voices are.

The model is **Higgs TTS 3** (Higgs Audio v3 TTS, 4B) by Boson AI USA, Inc.,
published as [bosonai/higgs-tts-3-4b](https://huggingface.co/bosonai/higgs-tts-3-4b)
under the **Boson Higgs TTS 3 Research and Non-Commercial License**
([Boson-Higgs-TTS-3-LICENSE.txt](Boson-Higgs-TTS-3-LICENSE.txt); the attribution
it asks for is in [NOTICE](NOTICE)).

In short, and the licence itself is what counts:

- Research and non-commercial use is free.
- Digital creators may also publish and monetize creative content made with
  it (videos, podcasts, social posts) under its *Creator Use Grant*, if they
  credit Boson AI's Higgs Audio in the audio or in the accompanying text, for
  example: "This audio was created with Boson AI's Higgs Audio —
  https://www.boson.ai/higgs-audio".
- Other commercial use (a product, a hosted service, resale) needs a separate
  licence from Boson AI.
- Cloning the voice of a real person needs their explicit consent;
  impersonation, fraud and election deception are forbidden (section IV(b)).

The add-on uses the model as converted to one GGUF file, with 8-bit (Q8_0)
matrices, by the audio.cpp project, published in
[audio-cpp/audio.cpp-gguf](https://huggingface.co/audio-cpp/audio.cpp-gguf).
It is fetched at the revision `engine.MODEL_REVISION` names (in the add-on's
source, `expressive_speech_addon/engine.py`) and checked against its pinned
sha256.

| File | What it is | When it downloads |
|------|------------|-------------------|
| `Higgs-Audio-v3-TTS-4B-GGUF/higgs-audio-v3-tts-4b-q8_0.gguf` (5.1 GB) | Higgs TTS 3 with its text tokenizer and the Higgs audio tokenizer | The first line |

## The preset voices

`bin/_internal/expressive_speech_addon/presets/` holds eight short clips, each
a voice Higgs TTS 3 itself made from a fixed sentence and seed, with no
reference recording (the add-on's `tools/make_presets.py`). No person's voice
was recorded for them. As outputs of the model they come under its licence's
terms of use.
