#!/usr/bin/env python3
"""
Media QA helper for vertical POV short dramas:
1) `strips`: probe generated raw clips and render 8-frame 1fps contact strips
   with explicit font discovery (safe against missing Fontconfig configs).
2) `qa`: probe final MP4, extract keyframe JPGs for visual inspection, and extract
   `final_audio.mp3` for mandatory full-track listening QA.
"""

import argparse
import shutil
import subprocess
from pathlib import Path


def run(cmd, capture=True):
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stdout or ''}")
    return proc.stdout or ""


def find_mono_font():
    for p in [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]:
        if Path(p).exists():
            return p
    return None


def cmd_strips(args):
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    font = find_mono_font()
    for idx, clip in enumerate(args.inputs, start=1):
        clip_path = Path(clip)
        dur = run([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(clip_path),
        ]).strip()
        stream = run([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(clip_path),
        ]).strip()
        print(f"Shot {idx}: {clip_path.name} | dur={dur}s | stream={stream}")

        strip_path = out_dir / f"shot{idx}_strip.jpg"
        if font:
            escaped_font = font.replace("\\", "/").replace(":", "\\:")
            vf = (
                f"fps=1,drawtext=fontfile='{escaped_font}':text='%{{pts\\:hms}}':"
                f"x=10:y=10:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.6,scale=180:-1,tile=8x1"
            )
            try:
                run(["ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-vf", vf, "-frames:v", "1", str(strip_path)])
            except RuntimeError:
                run(["ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-vf", "fps=1,scale=180:-1,tile=8x1", "-frames:v", "1", str(strip_path)])
        else:
            run(["ffmpeg", "-y", "-v", "error", "-i", str(clip_path), "-vf", "fps=1,scale=180:-1,tile=8x1", "-frames:v", "1", str(strip_path)])
        print(f"  -> {strip_path}")


def cmd_qa(args):
    video = Path(args.video)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-of", "default=noprint_wrappers=1", str(video),
    ])
    print(probe.strip())

    dur_line = [ln for ln in probe.splitlines() if ln.startswith("duration=")]
    total_dur = float(dur_line[0].split("=", 1)[1]) if dur_line else 30.0

    if args.timestamps:
        pts = [t.strip() for t in args.timestamps.split(",") if t.strip()]
    else:
        pts = [f"{max(0.5, total_dur * r):.2f}" for r in (0.08, 0.30, 0.45, 0.68, 0.84, 0.96)]

    for idx, ts in enumerate(pts, start=1):
        jpg = out_dir / f"qa_frame_{idx}_{ts.replace('.', '_')}s.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", ts, "-i", str(video), "-frames:v", "1", str(jpg)])
        print(f"Frame {idx} (@{ts}s) -> {jpg}")

    audio_mp3 = out_dir / "final_audio.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-c:a", "libmp3lame", "-q:a", "2", str(audio_mp3)])
    print(f"Audio track -> {audio_mp3}")


def cmd_lastframe(args):
    video = Path(args.video)
    out = Path(args.out)
    dur_str = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(video),
    ]).strip()
    dur = float(dur_str)
    if args.timestamp is not None:
        ts = max(0.0, min(float(args.timestamp), max(0.0, dur - 0.02)))
    else:
        ts = max(0.0, dur - float(args.offset_from_end))
    out.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}",
        "-i", str(video), "-frames:v", "1", "-q:v", "2", str(out),
    ])
    dims = run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0", str(out),
    ]).strip()
    print(f"Extracted relay frame (@{ts:.3f}s / {dur:.3f}s) -> {out} ({dims})")


def main():
    assert shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe must be on PATH"
    parser = argparse.ArgumentParser(description="Extract Flow clip strips or final episode QA frames/audio.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_strips = sub.add_parser("strips", help="Generate 8-frame contact strips for raw clips")
    p_strips.add_argument("--inputs", nargs="+", required=True, help="Ordered list of clip MP4 paths")
    p_strips.add_argument("--out-dir", required=True, help="Output directory for contact strips")
    p_strips.set_defaults(func=cmd_strips)

    p_qa = sub.add_parser("qa", help="Extract keyframe JPGs and final_audio.mp3 from final video")
    p_qa.add_argument("--video", required=True, help="Path to final composed MP4")
    p_qa.add_argument("--out-dir", required=True, help="Output directory for QA artifacts")
    p_qa.add_argument("--timestamps", default="", help="Comma-separated timestamps in seconds (e.g. 2.5,11.1,14.0)")
    p_qa.set_defaults(func=cmd_qa)

    p_lf = sub.add_parser("lastframe", help="Extract a clean end-frame JPG for one-take relay chaining")
    p_lf.add_argument("--video", required=True, help="Path to source clip MP4")
    p_lf.add_argument("--out", required=True, help="Output JPG path")
    p_lf.add_argument("--offset-from-end", type=float, default=0.12, help="Seconds before clip end to sample (default: 0.12)")
    p_lf.add_argument("--timestamp", type=float, default=None, help="Explicit timestamp in seconds (overrides --offset-from-end)")
    p_lf.set_defaults(func=cmd_lastframe)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
