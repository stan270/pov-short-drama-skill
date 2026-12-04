"""Regression tests for v2 compose_pov_episode.py and extract_strips_and_qa.py features."""
import array
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "pov-short-drama" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import compose_pov_episode as cpe  # noqa: E402


SR = 44100


def run_lavfi_pipeline(cfg, assets_dir):
    plan = cpe.build_pipeline(cfg, assets_dir, dry_run=False)
    cmd = plan["cmd"]
    fc_idx = cmd.index("-filter_complex")
    args = cmd[4:fc_idx]
    lavfi_map = {
        "SHOT1.mp4": "testsrc2=s=720x1280:r=24:d=3.5",
        "SHOT2.mp4": "testsrc2=s=720x1280:r=24:d=3.5",
    }
    new = ["ffmpeg", "-hide_banner", "-v", "error"]
    i = 0
    while i < len(args):
        if args[i] == "-i":
            src = args[i + 1]
            if src in lavfi_map:
                new += ["-f", "lavfi", "-i", lavfi_map[src]]
            else:
                new += ["-i", src]
            i += 2
        else:
            new.append(args[i])
            i += 1
    dur = f"{plan['total_dur']:.3f}"
    new += [
        "-filter_complex", cmd[fc_idx + 1],
        "-map", "[vout]", "-t", dur, "-f", "null", "nullout",
        "-map", "[aout]", "-t", dur, "-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1",
    ]
    proc = subprocess.run(new, capture_output=True)
    samples = array.array("f")
    samples.frombytes(proc.stdout[: len(proc.stdout) // 4 * 4])
    if sys.byteorder == "big":
        samples.byteswap()
    return proc, samples, plan


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe not found on PATH")
class ComposeFeaturesTests(unittest.TestCase):
    def test_whip_right_and_whip_left_render_with_blur(self):
        for ttype, expected_xfade in (("whip_right", "slideleft"), ("whip_left", "slideright")):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                cfg = {
                    "output": {"video": str(tmp_path / "out.mp4"), "width": 720, "height": 1280, "fps": 24},
                    "shots": [
                        {"file": "SHOT1.mp4", "trim_start": 0.0, "trim_end": 2.0, "transition_in": {"type": "none"}},
                        {
                            "file": "SHOT2.mp4",
                            "trim_start": 0.0,
                            "trim_end": 2.0,
                            "transition_in": {"type": ttype, "duration": 0.15, "blur_x": 20},
                        },
                    ],
                }
                proc, samples, plan = run_lavfi_pipeline(cfg, tmp_path / "assets")
                self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
                self.assertAlmostEqual(plan["total_dur"], 3.85, delta=0.01)
                self.assertAlmostEqual(len(samples) / SR, plan["total_dur"], delta=0.05)
                self.assertIn(f"xfade=transition={expected_xfade}:duration=0.150", plan["filter_complex"])
                self.assertIn("avgblur=sizeX=20:sizeY=1:enable='between(t,1.850,2.000)'", plan["filter_complex"])

    def test_seamless_transition_uses_concat(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg = {
                "output": {"video": str(tmp_path / "out.mp4"), "width": 720, "height": 1280, "fps": 24},
                "shots": [
                    {"file": "SHOT1.mp4", "trim_start": 0.0, "trim_end": 2.0, "transition_in": {"type": "none"}},
                    {"file": "SHOT2.mp4", "trim_start": 0.0, "trim_end": 2.0, "transition_in": {"type": "seamless", "duration": 0.0}},
                ],
            }
            proc, samples, plan = run_lavfi_pipeline(cfg, tmp_path / "assets")
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
            self.assertAlmostEqual(plan["total_dur"], 4.0, delta=0.01)
            self.assertAlmostEqual(len(samples) / SR, 4.0, delta=0.05)
            self.assertIn("concat=n=2:v=1:a=0,settb=AVTB[vm1]", plan["filter_complex"])

    def test_skateboard_stop_foley_preset_and_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            wav_path = tmp_path / "skate.wav"
            cpe.synth_skateboard_stop(wav_path)
            self.assertTrue(wav_path.exists())
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 1)
                self.assertEqual(wf.getframerate(), SR)
                self.assertGreater(wf.getnframes(), SR)
                pcm = array.array("h")
                pcm.frombytes(wf.readframes(wf.getnframes()))
            rms = math.sqrt(sum((x / 32767.0) ** 2 for x in pcm) / len(pcm))
            self.assertGreater(rms, 0.01)

            cfg = {
                "output": {"video": str(tmp_path / "out.mp4"), "width": 720, "height": 1280, "fps": 24},
                "shots": [
                    {"file": "SHOT1.mp4", "trim_start": 0.0, "trim_end": 2.5, "transition_in": {"type": "none"}},
                ],
                "sfx": [{"preset": "skateboard_stop", "start": 0.5, "volume": 0.9}],
            }
            proc, samples, plan = run_lavfi_pipeline(cfg, tmp_path / "assets")
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
            sfx_rms = math.sqrt(sum(x * x for x in samples[int(0.6 * SR):int(1.8 * SR)]) / int(1.2 * SR))
            self.assertGreater(sfx_rms, 0.01)

    def test_multi_speaker_captions_and_cover_height_1281(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src_img = tmp_path / "cover_src.jpg"
            Image.new("RGB", (720, 1281), (120, 140, 130)).save(src_img)
            out_cover = tmp_path / "cover_out.jpg"
            assets_dir = tmp_path / "assets"

            cfg = {
                "output": {
                    "video": str(tmp_path / "out.mp4"),
                    "cover": str(out_cover),
                    "width": 720,
                    "height": 1281,
                    "fps": 24,
                },
                "shots": [
                    {"file": "SHOT1.mp4", "trim_start": 0.0, "trim_end": 2.0, "transition_in": {"type": "none"}},
                ],
                "speakers": {
                    "friend": {
                        "label": "Friend",
                        "color": [218, 250, 236, 248],
                        "accent": [150, 236, 200, 245],
                        "show_label": True,
                    }
                },
                "captions": [
                    {"text": "Catch this", "speaker": "friend", "start": 0.2, "end": 1.6}
                ],
                "cover": {
                    "source_image": str(src_img),
                    "top_tag": "TEST TAG",
                    "title": "Test Title",
                    "subtitle": "Test Subtitle",
                },
            }
            cpe.build_pipeline(cfg, assets_dir, dry_run=False)
            cap_png = assets_dir / "cap_0.png"
            self.assertTrue(cap_png.exists())
            with Image.open(cap_png) as im:
                self.assertEqual(im.mode, "RGBA")
                self.assertEqual(im.size, (720, 1281))
                self.assertIsNotNone(im.getbbox())
            self.assertTrue(out_cover.exists())
            with Image.open(out_cover) as cov:
                self.assertEqual(cov.size, (720, 1281))

    def test_extract_lastframe_subcommand(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            clip = tmp_path / "clip.mp4"
            out_jpg = tmp_path / "relay" / "K_next.jpg"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=s=720x1280:r=24:d=2.0",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip),
            ], check=True)
            proc = subprocess.run([
                sys.executable, str(SCRIPTS / "extract_strips_and_qa.py"),
                "lastframe", "--video", str(clip), "--out", str(out_jpg), "--offset-from-end", "0.12",
            ], capture_output=True, text=True, check=True)
            self.assertIn("Extracted relay frame", proc.stdout)
            self.assertTrue(out_jpg.exists())
            with Image.open(out_jpg) as img:
                self.assertEqual(img.size, (720, 1280))


if __name__ == "__main__":
    unittest.main()
