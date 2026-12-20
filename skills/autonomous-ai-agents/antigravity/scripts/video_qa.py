#!/usr/bin/env python3
"""Technical QA for a generated video before delivery.

Checks container, duration, frame size/aspect, fps, audio presence and
integrated loudness (EBU R128), plus black frames at head/tail.

Usage:
  python video_qa.py clip.mp4
  python video_qa.py clip.mp4 --ratio 9:16 --max-duration 32 --require-audio
  python video_qa.py clip.mp4 --json

Exit codes: 0 = pass (warnings allowed), 1 = hard failure, 2 = usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RATIOS = {"9:16": 9 / 16, "16:9": 16 / 9, "1:1": 1.0, "4:5": 4 / 5, "4:3": 4 / 3}


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    return p.returncode, (p.stderr or "") + (p.stdout or "")


def probe(path: Path) -> dict:
    code, out = run([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ])
    if code != 0:
        raise RuntimeError(out.strip()[:400] or "ffprobe failed")
    return json.loads(out)


def loudness(path: Path) -> float | None:
    code, out = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-map", "0:a:0", "-af", "ebur128=framelog=quiet", "-f", "null", "-",
    ])
    if code != 0:
        return None
    vals = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", out)
    return float(vals[-1]) if vals else None


def black_runs(path: Path, min_dur: float = 0.10) -> list[dict]:
    code, out = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", f"blackdetect=d={min_dur}:pix_th=0.10", "-an", "-f", "null", "-",
    ])
    runs = []
    for m in re.finditer(
        r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", out
    ):
        runs.append({"start": float(m.group(1)), "end": float(m.group(2)),
                     "duration": float(m.group(3))})
    return runs


def main() -> int:
    ap = argparse.ArgumentParser(description="Technical QA for a video file.")
    ap.add_argument("file")
    ap.add_argument("--ratio", choices=sorted(RATIOS), help="expected aspect ratio")
    ap.add_argument("--max-duration", type=float, default=0.0, help="seconds; 0 = no limit")
    ap.add_argument("--require-audio", action="store_true")
    ap.add_argument("--loudness-range", default="-26,-9", help="acceptable integrated LUFS")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        print("ffprobe/ffmpeg not on PATH", file=sys.stderr)
        return 2
    path = Path(args.file).expanduser()
    if not path.is_file():
        print(f"not found: {path}", file=sys.stderr)
        return 2

    info = probe(path)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    fails: list[str] = []
    warns: list[str] = []
    if not video:
        fails.append("no video stream")
        result = {"file": str(path), "status": "FAIL", "fails": fails, "warns": warns}
        print(json.dumps(result, indent=2) if args.json else "FAIL: no video stream")
        return 1

    duration = float(info.get("format", {}).get("duration") or video.get("duration") or 0)
    width, height = int(video.get("width") or 0), int(video.get("height") or 0)
    ratio = (width / height) if height else 0
    num, den = (video.get("r_frame_rate") or "0/1").split("/")
    fps = (float(num) / float(den)) if float(den or 0) else 0.0
    size_mb = path.stat().st_size / (1024 * 1024)

    if duration <= 0:
        fails.append("duration is zero/unreadable")
    if args.max_duration and duration > args.max_duration + 0.05:
        fails.append(f"duration {duration:.2f}s exceeds limit {args.max_duration:.2f}s")
    if args.ratio:
        target = RATIOS[args.ratio]
        if width == 0 or height == 0:
            fails.append("frame size unreadable")
        elif abs(ratio - target) / target > 0.01:
            fails.append(f"aspect {width}x{height} is not {args.ratio}")
    if video.get("codec_name") not in {"h264", "hevc", "vp9", "av1"}:
        warns.append(f"unusual video codec: {video.get('codec_name')}")
    if fps and not (23.0 <= fps <= 61.0):
        warns.append(f"unusual fps: {fps:.2f}")
    if args.require_audio and not audio:
        fails.append("no audio stream")
    if not audio:
        warns.append("silent (no audio stream)")

    lufs = loudness(path) if audio else None
    lo, hi = (float(x) for x in args.loudness_range.split(","))
    if lufs is not None and not (lo <= lufs <= hi):
        warns.append(f"integrated loudness {lufs:.1f} LUFS outside {lo:g}..{hi:g}")

    blacks = black_runs(path)
    head_black = [b for b in blacks if b["start"] <= 0.01]
    tail_black = [b for b in blacks if b["end"] >= duration - 0.05]
    if head_black:
        fails.append(f"starts on black for {head_black[0]['duration']:.2f}s")
    if tail_black:
        warns.append(f"ends on black for {tail_black[0]['duration']:.2f}s")

    result = {
        "file": str(path),
        "status": "FAIL" if fails else ("WARN" if warns else "PASS"),
        "duration_s": round(duration, 3),
        "frame": f"{width}x{height}",
        "aspect": f"{width / height:.3f}" if height else None,
        "fps": round(fps, 3),
        "video_codec": video.get("codec_name"),
        "audio": (f"{audio.get('codec_name')} {audio.get('channels')}ch "
                  f"{audio.get('sample_rate')}Hz") if audio else None,
        "loudness_lufs": lufs,
        "size_mb": round(size_mb, 2),
        "black_runs": blacks[:10],
        "fails": fails,
        "warns": warns,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{result['status']}: {path.name}")
        print(f"  {result['frame']}  {fps:.2f}fps  {duration:.2f}s  {size_mb:.2f} MB  "
              f"{video.get('codec_name')}")
        print(f"  audio: {result['audio'] or 'none'}"
              + (f"  loudness: {lufs:.1f} LUFS" if lufs is not None else ""))
        for f in fails:
            print(f"  FAIL  {f}")
        for w in warns:
            print(f"  warn  {w}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
