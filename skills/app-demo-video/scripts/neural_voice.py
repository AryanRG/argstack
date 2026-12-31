# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["kokoro-onnx==0.4.9"]
# ///
"""Generate all narration takes with a single, local Kokoro session.

Run with --phonemes to print what each line will sound like instead of voicing it: the fastest way to
catch a misread word ("A I" is read as "uh eye"; "5,000,000" as a string of zeros) before rendering."""
import json, sys, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

def load(s):
    assets = Path(s.get('model_dir', '~/.local/share/t3-shared-skills/voice-models/kokoro-v1')).expanduser()
    # The full-precision model sounds cleaner than the small quantised one; use it when it is installed.
    names = [s['model']] if s.get('model') else ['kokoro-v1.0.onnx', 'kokoro-v1.0.fp16.onnx', 'kokoro-v1.0.int8.onnx']
    model = next((assets/n for n in names if (assets/n).exists()), None)
    if not model: raise ValueError(f'No Kokoro model in {assets}')
    return Kokoro(str(model), str(assets/'voices-v1.0.bin'))

def main(job, phonemes=False):
    data = json.loads(job.read_text())
    if 'shots' in data:  # an edit list works too
        data = {'settings': data.get('voiceover', {}), 'lines': [x.get('spoken', x.get('caption', '')) for x in data['shots']]}
    s = data['settings']; model = load(s); lang = s.get('lang', 'en-us')
    speed = float(s.get('speed', 1.0))
    if not .8 <= speed <= 1.2: raise ValueError('Use speed 0.8–1.2 and write lines that fit the scene.')
    for i, text in enumerate(data['lines'], 1):
        if not text.strip(): continue
        if phonemes: print(f'{i:02} {text}\n   {model.tokenizer.phonemize(text, lang)}'); continue
        audio, rate = model.create(text, voice=s.get('voice', 'af_heart'), speed=speed, lang=lang)
        if not len(audio) or not np.isfinite(audio).all(): raise ValueError(f'Invalid audio in shot {i}')
        with wave.open(str(job.parent/f'line-{i}.wav'), 'wb') as w:
            w.setparams((1, 2, rate, 0, 'NONE', 'not compressed')); w.writeframes((np.clip(audio, -1, 1)*32767).astype('<i2').tobytes())

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--phonemes']; main(Path(args[0]), '--phonemes' in sys.argv)
