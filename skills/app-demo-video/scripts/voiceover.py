"""Build shot-timed narration: one spoken take per shot, laid on the 30 fps cut.

Engines: "macos" (offline `say`), "kokoro" (offline neural), "openai" (hosted, only when the user asks for it:
the script text leaves this machine), "files" (takes you already have, <dir>/line-<n>.wav, such as a human recording)."""
from pathlib import Path
import json, math, shutil, subprocess, wave

RATE = 48000
ENGINES = ('macos', 'kokoro', 'openai', 'files')

def stamp(samples):
    ms = round(samples * 1000 / RATE)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'

def spoken(shot):
    return shot.get('spoken', shot.get('caption', '')).strip()

def synthesize(shots, settings, tmp, base):
    """Return one 48 kHz mono 16-bit PCM take per shot, or None for a silent shot."""
    engine = settings.get('engine', 'macos'); texts = [spoken(s) for s in shots]
    if engine not in ENGINES: raise ValueError('Unknown voiceover engine')
    if not any(texts): raise ValueError('Voiceover enabled but no spoken lines')
    here = Path(__file__).parent
    if engine in ('kokoro', 'openai'):
        job = tmp/'voice-job.json'; job.write_text(json.dumps({'settings': settings, 'lines': texts}))
        helper = ['uv', 'run', '--python', '3.12', '--script', str(here/'neural_voice.py')] if engine == 'kokoro' else ['python3', str(here/'openai_voice.py')]
        subprocess.run([*helper, str(job)], check=True)
    if engine == 'macos':
        say = shutil.which('say'); voice = settings.get('voice', 'Samantha'); speed = settings.get('words_per_minute', 170)
        if not say: raise ValueError('Local voiceover requires macOS say; supply a narration audio file on other hosts.')
        if not isinstance(speed, int) or not 90 <= speed <= 240: raise ValueError('words_per_minute must be 90–240')
    takes = []
    for i, text in enumerate(texts, 1):
        if not text: takes.append(None); continue
        if engine == 'files': source = (base/settings['dir']/f'line-{i}.wav').resolve()
        elif engine == 'macos':
            line = tmp/f'line-{i}.txt'; line.write_text(text); source = tmp/f'line-{i}.aiff'
            subprocess.run([say, '-v', voice, '-r', str(speed), '-f', str(line), '-o', str(source)], check=True)
        else: source = tmp/f'line-{i}.wav'
        if not source.exists(): raise ValueError(f'Shot {i}: no voice take at {source}')
        pcm = subprocess.check_output(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(source),
            '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse',
            '-ac', '1', '-ar', str(RATE), '-c:a', 'pcm_s16le', '-f', 's16le', 'pipe:1'])
        if not pcm: raise ValueError(f'Shot {i}: empty voice take')
        takes.append(pcm)
    return takes

def assemble(shots, frames, takes, tmp, delivery):
    """Lay each take on its shot, write voiceover.vtt, and return the levelled track."""
    transcript = ['WEBVTT', '']; elapsed = 0; raw = tmp/'voice-track.wav'
    with wave.open(str(raw), 'wb') as track:
        track.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        for i, (shot, n, pcm) in enumerate(zip(shots, frames, takes), 1):
            budget = n * (RATE//30)
            if pcm is None:
                track.writeframes(b'\0\0' * budget); elapsed += budget; continue
            delay = float(shot.get('voice_start', 0.28))
            if not math.isfinite(delay) or delay < 0: raise ValueError(f'Invalid voice_start in shot {i}')
            offset = round(delay * RATE); length = len(pcm)//2; tail = budget-offset-length
            if tail < RATE//10:
                raise ValueError(f'Shot {i}: voice needs {delay+length/RATE+.1:.2f}s, shot has {budget/RATE:.2f}s. Shorten the line, extend the footage, or set "hold": true.')
            track.writeframes(b'\0\0'*offset + pcm + b'\0\0'*tail)
            transcript.extend([stamp(elapsed+offset)+' --> '+stamp(elapsed+offset+length), spoken(shot), ''])
            elapsed += budget
    (delivery/'voiceover.vtt').write_text('\n'.join(transcript)+'\n')
    mix = tmp/'voice-mix.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', str(raw), '-af',
        'loudnorm=I=-16:LRA=7:TP=-1.5', '-ar', str(RATE), '-c:a', 'pcm_s16le', str(mix)], check=True)
    return mix
