"""Generate narration takes with OpenAI speech. The script text is sent to OpenAI: use only when the user asks for this voice.

Settings: voice (default "marin"), model (default "gpt-4o-mini-tts"), instructions (delivery notes), and the key from
key_file (a path) or the OPENAI_API_KEY environment variable. The key is never printed or written anywhere."""
import json, os, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

def speak(key, body):
    request = urllib.request.Request('https://api.openai.com/v1/audio/speech', data=json.dumps(body).encode(),
        headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=120) as response: return response.read()
        except urllib.error.HTTPError as error:
            error.close()
            if error.code in (429, 500, 502, 503) and attempt < 3: time.sleep(3 * (attempt + 1)); continue
            raise SystemExit(f'OpenAI speech failed: {error.code}')
        except urllib.error.URLError as error:
            if attempt < 3: time.sleep(3); continue
            raise SystemExit(f'OpenAI speech failed: {error}')

def main(job):
    data = json.loads(job.read_text()); s = data['settings']
    key = Path(s['key_file']).expanduser().read_text().strip() if s.get('key_file') else os.environ.get('OPENAI_API_KEY', '')
    if not key: raise SystemExit('OpenAI voice needs key_file in the voiceover settings or OPENAI_API_KEY in the environment')
    for i, text in enumerate(data['lines'], 1):
        if not text.strip(): continue
        body = {'model': s.get('model', 'gpt-4o-mini-tts'), 'voice': s.get('voice', 'marin'), 'input': text, 'response_format': 'wav'}
        if s.get('instructions'): body['instructions'] = s['instructions']
        raw = job.parent/f'line-{i}.raw.wav'; raw.write_bytes(speak(key, body))
        # The service streams a wav without a length in its header; rewrite it as a plain file.
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(raw), '-ac', '1', '-c:a', 'pcm_s16le', str(job.parent/f'line-{i}.wav')], check=True)
        raw.unlink()

if __name__ == '__main__': main(Path(sys.argv[1]))
