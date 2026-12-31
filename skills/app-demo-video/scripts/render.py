# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow==12.0.0"]
# ///
"""Render a JSON edit list of recorded app clips. Requires ffmpeg and ffprobe.

A shot is either footage ({"clip", "start", "duration", "label", "caption"}) or a full-frame
card ({"card": {"headline", "kicker", "sub", "points" or "columns", "note", "shown"}, "duration"}).
Add "hold": true to let a shot freeze on its last frame until its spoken line has finished.
Run with --timing to voice the lines and print how each one fits its shot, without encoding video.
Top-level "scale": 2 renders 3840x2160 for footage recorded at 3456x1728 or larger; the layout is the same, twice the pixels."""
import argparse, json, math, shutil, subprocess, tempfile
from pathlib import Path
from voiceover import RATE, assemble, synthesize
from PIL import Image, ImageDraw, ImageFont

MAX_SHOTS = 40
S = 1  # 1 renders 1920x1080, 2 renders 3840x2160
MAT, INK, SOFT, LIME = '#172622', '#fffaf0', '#d8dfcf', '#d6e79e'
FONTS = {  # first one found wins; set top-level "font": {"regular": path, "bold": path} to match the product
    False: ['~/Library/Fonts/Inter-Regular.otf', '/Library/Fonts/Inter-Regular.otf', '/System/Library/Fonts/Supplemental/Arial.ttf', 'DejaVuSans.ttf'],
    True: ['~/Library/Fonts/Inter-SemiBold.otf', '/Library/Fonts/Inter-SemiBold.otf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'DejaVuSans-Bold.ttf'],
}

def ff(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *map(str, args)], check=True)

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-of', 'json', '-show_streams', '-show_format', path]))

def font(size, heavy=False):
    for name in FONTS[heavy]:
        try: return ImageFont.truetype(str(Path(name).expanduser()), size * S)
        except OSError: pass
    raise ValueError('Install Inter, Arial or DejaVu Sans for readable captions')

def drawtext(d, xy, text, size, color, width, bold=False):
    f = font(size, bold)
    if not text.strip() or '\n' in text or d.textlength(text, font=f) > width * S: raise ValueError('Shorten this label to fit: ' + text)
    d.text((xy[0] * S, xy[1] * S), text, font=f, fill=color, anchor='lm')

def box(*v):
    return tuple(x * S for x in v)

def wrap(d, text, f, width, most):
    lines, line = [], ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        if d.textlength(trial, font=f) <= width * S: line = trial
        else:
            if not line: raise ValueError('Shorten this word to fit a card: ' + word)
            lines.append(line); line = word
    lines.append(line)
    if len(lines) > most: raise ValueError(f'Shorten this card text to {most} lines: ' + text)
    return lines

def card_image(card, progress, path):
    """A full-frame title, chapter or closing card: kicker, headline, sub line, then up to four points or two columns, and a small note.
    "shown": n draws only the first n points (or columns) while keeping the layout of the full card, for a reveal over several shots."""
    bg = Image.new('RGB', box(1920, 1080), MAT); d = ImageDraw.Draw(bg); x, width = 200, 1520
    columns = card.get('columns') or []; points = card.get('points', [])
    if columns and points: raise ValueError('A card takes points or columns, not both')
    if len(points) > 4: raise ValueError('A card takes at most four points')
    if columns and (len(columns) != 2 or any(len(c.get('points', [])) > 4 for c in columns)): raise ValueError('A card takes two columns of at most four points')
    shown = card.get('shown', len(columns) or len(points))
    blocks = []  # (lines, font, color, line height, gap before, bullet, visible)
    if card.get('kicker'): f = font(30, True); blocks.append((wrap(d, card['kicker'].upper(), f, width, 1), f, LIME, 40, 0, False, True))
    f = font(80 if columns else 104, True); blocks.append((wrap(d, card['headline'], f, width, 3), f, INK, 96 if columns else 122, 30, False, True))
    if card.get('sub'): f = font(50); blocks.append((wrap(d, card['sub'], f, width, 3), f, SOFT, 68, 34, False, True))
    for j, p in enumerate(points): f = font(42); blocks.append((wrap(d, p, f, width - 60, 2), f, INK, 58, 54 if j == 0 else 22, True, j < shown))
    cols = []  # per column: its own blocks, laid out side by side under the blocks above
    for c in columns:
        f = font(44, True); own = [(wrap(d, c['title'], f, 700, 2), f, LIME, 58, 0, False)]
        for j, p in enumerate(c.get('points', [])): f = font(35); own.append((wrap(d, p, f, 700 - 46, 2), f, INK, 48, 34 if j == 0 else 20, True))
        cols.append(own)
    tall = max((sum(len(lines) * lh + gap for lines, _, _, lh, gap, _ in own) for own in cols), default=0)
    height = sum(len(lines) * lh + gap for lines, _, _, lh, gap, _, _ in blocks) + (64 + tall if cols else 0)
    y = (1080 - height) // 2 + 12
    d.rectangle(box(x, y - 46, x + 96, y - 38), fill='#c7dd8c')
    for lines, f, color, lh, gap, bullet, visible in blocks:
        y += gap
        if bullet and visible: d.rectangle(box(x, y + lh // 2 - 7, x + 14, y + lh // 2 + 7), fill='#c7dd8c')
        for n, line in enumerate(lines):
            lead = line.split(': ')[0] + ':' if bullet and n == 0 and 0 < line.find(': ') < 14 else ''  # "Route: ..." gets its lead word picked out
            if visible and lead:
                heavy = ImageFont.truetype(f.path.replace('Regular', 'SemiBold'), f.size) if 'Regular' in f.path else f
                d.text(box(x + 60, y + lh // 2), lead, font=heavy, fill=LIME, anchor='lm')
                d.text((x * S + 60 * S + d.textlength(lead + ' ', font=heavy), (y + lh // 2) * S), line[len(lead) + 1:], font=f, fill=color, anchor='lm')
            elif visible: d.text(box(x + (60 if bullet else 0), y + lh // 2), line, font=f, fill=color, anchor='lm')
            y += lh
    for k, own in enumerate(cols[:shown]):
        cx = x + k * 820; cy = y + 64
        if k: d.rectangle(box(cx - 62, cy, cx - 60, cy + tall), fill='#394d43')
        for lines, f, color, lh, gap, bullet in own:
            cy += gap
            if bullet: d.rectangle(box(cx, cy + lh // 2 - 6, cx + 12, cy + lh // 2 + 6), fill='#c7dd8c')
            for line in lines:
                d.text(box(cx + (46 if bullet else 0), cy + lh // 2), line, font=f, fill=color, anchor='lm'); cy += lh
    if card.get('note'): drawtext(d, (x, 1010), card['note'], 24, '#9fb0a0', width)
    d.rectangle(box(0, 1073, 1920, 1080), fill='#394d43'); d.rectangle(box(0, 1073, round(1920 * progress), 1080), fill='#c7dd8c')
    bg.save(path)

def same_card(a, b):
    """Two shots of one card that differ only in how much is shown: the second builds on the first instead of fading in."""
    strip = lambda c: {k: v for k, v in c.items() if k != 'shown'}
    return a is not None and b is not None and strip(a) == strip(b)

def mat_image(m, s, i, total, path):
    bg = Image.new('RGB', box(1920, 1080), MAT); d = ImageDraw.Draw(bg)
    drawtext(d, (96, 40), m['brand'], 28, '#ebf2df', 650, True)
    drawtext(d, (840, 40), m['title'], 24, SOFT, 840)
    drawtext(d, (1720, 40), f'{i:02} / {total:02}', 21, LIME, 175)
    d.rounded_rectangle(box(91, 79, 1829, 953), radius=4 * S, fill='#899586')
    drawtext(d, (96, 986), s['label'].upper(), 20, LIME, 1730, True)
    drawtext(d, (96, 1030), s['caption'], 39, INK, 1730)
    d.rectangle(box(0, 1073, 1920, 1080), fill='#394d43'); d.rectangle(box(0, 1073, round(1920 * i / total), 1080), fill='#c7dd8c')
    bg.save(path)

def timestamp(frames):
    ms = round(frames * 1000 / 30); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}'

def plan(m, base, tmp):
    """Frames per shot. With generated voiceover the lines are voiced first, so a shot marked "hold" can stretch to its line."""
    shots = m['shots']; frames = [round(float(s['duration']) * 30) for s in shots]; holds = [0] * len(shots); takes = None
    if 'voiceover' in m:
        takes = synthesize(shots, m['voiceover'], tmp, base)
        for i, (s, take) in enumerate(zip(shots, takes)):
            if take is None: continue
            need = math.ceil((float(s.get('voice_start', 0.28)) + len(take) / 2 / RATE + 0.3) * 30)
            if s.get('hold') and need > frames[i]: holds[i] = need - frames[i]; frames[i] = need
    return frames, holds, takes

def timing(m, frames, holds, takes):
    total = 0
    for i, s in enumerate(m['shots'], 1):
        n = frames[i - 1]; take = takes[i - 1] if takes else None; total += n
        if take is None: print(f'{i:02} {n / 30:6.2f}s  silent                         {s.get("label", "card")}'); continue
        start = float(s.get('voice_start', 0.28)); voice = len(take) / 2 / RATE; slack = n / 30 - start - voice
        flag = '  LINE DOES NOT FIT' if slack < 0.1 else ('  long silence' if slack > 2.5 else '')
        print(f'{i:02} {n / 30:6.2f}s  voice {voice:5.2f}s at {start:.2f}  held {holds[i - 1] / 30:4.2f}s  spare {slack:5.2f}s  {s.get("label", "card")}{flag}')
    print(f'total {total / 30:.1f}s ({int(total / 30 // 60)}:{int(total / 30 % 60):02})')

def render(manifest, out, timing_only=False):
    global S
    m = json.loads(manifest.read_text()); shots = m['shots']; base = manifest.parent; out = out.resolve(); S = int(m.get('scale', 1))
    if S not in (1, 2): raise ValueError('scale is 1 (1080p) or 2 (2160p)')
    if not shots or len(shots) > MAX_SHOTS: raise ValueError(f'Expected 1–{MAX_SHOTS} shots')
    if 'voiceover' in m and m.get('narration'): raise ValueError('Choose generated voiceover or supplied narration, not both')
    for kind, path in (m.get('font') or {}).items(): FONTS[kind == 'bold'].insert(0, str((base / path).expanduser()))
    if out.exists() and not timing_only: raise ValueError('Choose a new output directory')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp = Path(td); deliver = tmp / 'delivery'; deliver.mkdir(); elapsed = 0; subs = ['WEBVTT', '']; stills = []
        frames, holds, takes = plan(m, base, tmp)
        if timing_only: return timing(m, frames, holds, takes)
        for i, s in enumerate(shots, 1):
            n = frames[i - 1]; seg = tmp / f'seg{i}.mp4'; caption = s.get('caption') or (s.get('card') or {}).get('headline', '')
            if n < 30: raise ValueError(f'Shot {i} is shorter than one second')
            if s.get('caption') and len(s['caption'].split()) / (n / 30) > 3.5: raise ValueError(f'Shot {i}: caption needs more reading time')
            encode = ['-an', '-c:v', 'libx264', '-preset', 'veryfast' if S == 1 else 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', seg]
            if 'card' in s:
                before = shots[i - 2].get('card') if i > 1 else None
                if same_card(before, s['card']): shutil.copyfile(tmp / 'card.png', tmp / 'card-before.png')
                card_image(s['card'], i / len(shots), tmp / 'card.png')
                if same_card(before, s['card']):
                    ff('-loop', '1', '-framerate', '30', '-i', tmp / 'card-before.png', '-loop', '1', '-framerate', '30', '-i', tmp / 'card.png', '-filter_complex',
                       '[1:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[top];[0:v][top]overlay,format=yuv420p', '-frames:v', n, *encode)
                else: ff('-loop', '1', '-framerate', '30', '-i', tmp / 'card.png', '-vf', 'fade=t=in:st=0:d=0.35,format=yuv420p', '-frames:v', n, *encode)
            else:
                clip = (base / s['clip']).resolve(); pr = probe(clip); start = float(s.get('start', 0)); own = n - holds[i - 1]
                if not any(st['codec_type'] == 'video' for st in pr['streams']): raise ValueError('No video: ' + str(clip))
                if not math.isfinite(start) or start < 0 or start + own / 30 > float(pr['format']['duration']) + 0.03: raise ValueError(f'Shot {i} outside footage')
                mat_image(m, s, i, len(shots), tmp / 'mat.png')
                vf = (f'[1:v]setpts=PTS-STARTPTS,fps=30:start_time=0,trim=end_frame={own},tpad=stop_mode=clone:stop={holds[i - 1]},'
                      f'scale={1728 * S}:{864 * S}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad={1728 * S}:{864 * S}:(ow-iw)/2:(oh-ih)/2:color=0x18251f,setsar=1[v];'
                      f'[0:v][v]overlay={96 * S}:{84 * S}:shortest=1,format=yuv420p')
                ff('-loop', '1', '-framerate', '30', '-i', tmp / 'mat.png', '-ss', start, '-i', clip, '-filter_complex', vf, '-frames:v', n, *encode)
            if int(probe(seg)['streams'][0]['nb_frames']) != n: raise ValueError(f'Shot {i} is shorter than its edit')
            pic = tmp / f'shot{i}.jpg'; ff('-ss', max(0, n / 30 - 0.5), '-i', seg, '-frames:v', 1, pic); stills.append(pic)
            subs.extend([timestamp(elapsed) + ' --> ' + timestamp(elapsed + n), caption, '']); elapsed += n
        playlist = tmp / 'edit.txt'; playlist.write_text(''.join(f"file 'seg{i}.mp4'\n" for i in range(1, len(shots) + 1)))
        args = ['-f', 'concat', '-safe', '1', '-i', playlist]
        if takes is not None or m.get('narration'):
            audio = assemble(shots, frames, takes, tmp, deliver) if takes is not None else (base / m['narration']).resolve()
            pr = probe(audio)
            if not any(st['codec_type'] == 'audio' for st in pr['streams']) or float(pr['format']['duration']) > elapsed / 30 + .03: raise ValueError('Narration missing audio or exceeds edit duration')
            args += ['-i', audio, '-map', '0:v', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k']
        ff(*args, '-c:v', 'copy', '-movflags', '+faststart', deliver / 'demo.mp4')
        (deliver / 'captions.vtt').write_text('\n'.join(subs) + '\n')
        cover = next((p for p, s in zip(stills, shots) if s.get('poster')), stills[-1]); shutil.copyfile(cover, deliver / 'poster.jpg')
        sheet = Image.new('RGB', (480 * min(len(stills), 3), 270 * math.ceil(len(stills) / 3)), MAT)
        for j, p in enumerate(stills):
            with Image.open(p) as img: sheet.paste(img.resize((480, 270), Image.Resampling.LANCZOS), ((j % 3) * 480, (j // 3) * 270))
        sheet.save(deliver / 'contact-sheet.jpg', quality=95); deliver.rename(out)

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('manifest', type=Path); a.add_argument('output', type=Path, nargs='?', default=Path('demo-out'))
    a.add_argument('--timing', action='store_true', help='voice the lines and print how each fits its shot; no video is encoded')
    args = a.parse_args(); render(args.manifest.resolve(), args.output, args.timing)
