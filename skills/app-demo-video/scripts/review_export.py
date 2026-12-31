"""Local technical review of a rendered demo. No network or third-party Python packages."""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--narrated", action="store_true", help="fail on absent or effectively silent primary audio")
    a = p.parse_args()
    video = str(a.video.resolve(strict=True))
    meta = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video).stdout)
    v = next((s for s in meta["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if v is None:
        raise ValueError("No video stream")
    audio = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)
    flags, errors = [], []
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", video, "-map", f"0:{v['index']}", "-vf", "blackdetect=d=0.20:pix_th=0.05:pic_th=0.98"]
    if audio:
        cmd += ["-map", f"0:{audio['index']}", "-af", "loudnorm=print_format=json"]
    log = run(*cmd, "-f", "null", "-").stderr
    spans = [[float(x), float(y)] for x,y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)",log)]
    if spans:
        flags.append("Inspect near-black intervals: intentional fades and dark themes can also trigger these.")
    levels = None
    if audio:
        match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
        if not match:
            raise ValueError("Audio measurement missing from ffmpeg output")
        stats = json.loads(match.group())
        levels = {"integrated_LUFS":stats["input_i"], "true_peak_dBTP":stats["input_tp"]}
        if a.narrated and not math.isfinite(float(stats["input_i"])):
            errors.append("Narration requested but no measurable programme loudness.")
        if float(stats["input_tp"]) >= 0:
            flags.append("True peak reaches or exceeds 0 dBTP; inspect audio headroom.")
    elif a.narrated:
        errors.append("Narration requested but no audio track exists.")
    print(json.dumps({"size":[v["width"],v["height"]],"duration_seconds":float(meta["format"]["duration"]),
                      "fps":v["avg_frame_rate"],"audio":levels,"black_intervals_seconds":spans,
                      "review":flags,"errors":errors}, indent=2))
    return 2 if errors else 1 if flags else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:
        print(f"Media review failed: {e}",file=sys.stderr)
        sys.exit(2)
