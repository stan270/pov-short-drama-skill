"""Regression tests for the audio filtergraph of compose_pov_episode.py.

Runs the exact FFmpeg command produced by build_pipeline(dry_run=True), with every
input swapped for a local lavfi test source. Video goes to the null muxer and audio
is piped back into memory for analysis, so no media files are written and no
network or paid APIs are used.

Run from the repository root:
    python -m unittest discover -s tests -v
"""
import array
import math
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "pov-short-drama" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import compose_pov_episode as cpe  # noqa: E402

SR = 44100
LAVFI = {
    "SHOT1.mp4": "testsrc2=s=720x1280:r=24:d=3.5",
    "SHOT2.mp4": "testsrc2=s=720x1280:r=24:d=3.5",
    "VOX1.wav": "sine=frequency=1000:duration=1:sample_rate=24000",
    "VOX2.wav": "sine=frequency=1000:duration=1:sample_rate=24000",
    "SFX1.wav": "sine=frequency=3000:duration=0.3:sample_rate=44100",
    "BGM.mp3": "sine=frequency=220:duration=10:sample_rate=44100",
}


def make_cfg(n_vox, bgm, sfx=False):
    cfg = {
        "output": {"video": "OUT.mp4", "work_dir": "UNUSED", "width": 720, "height": 1280, "fps": 24},
        "shots": [
            {"file": "SHOT1.mp4", "trim_start": 0.0, "trim_end": 3.5, "transition_in": {"type": "none"}},
            {"file": "SHOT2.mp4", "trim_start": 0.0, "trim_end": 3.5, "transition_in": {"type": "hard"}},
        ],
        "voiceovers": [
            {"file": f"VOX{i + 1}.wav", "start": 1.0 + 2.0 * i, "volume": 1.0} for i in range(n_vox)
        ],
    }
    if sfx:
        cfg["sfx"] = [{"preset": "custom", "file": "SFX1.wav", "start": 2.5, "volume": 0.8}]
    if bgm:
        cfg["bgm"] = {
            "file": "BGM.mp3",
            "trim_start": 0.0,
            "volume_keyframes": [[0.0, 0.42]],
            "ducking": {"threshold": 0.025, "ratio": 3.5, "attack": 40, "release": 350},
        }
    return cfg


def render_audio(cfg):
    plan = cpe.build_pipeline(cfg, Path("UNUSED"), dry_run=True)
    cmd = plan["cmd"]
    fc_idx = cmd.index("-filter_complex")
    args = cmd[4:fc_idx]  # drop leading: ffmpeg -y -v warning
    new = ["ffmpeg", "-hide_banner", "-v", "error"]
    i = 0
    while i < len(args):
        if args[i] == "-i":
            new += ["-f", "lavfi", "-i", LAVFI[args[i + 1]]]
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


def tone_db(samples, t0, t1, freq):
    """Goertzel amplitude (dBFS) of a single tone inside [t0, t1)."""
    seg = samples[int(t0 * SR):int(t1 * SR)]
    n = len(seg)
    k = 2.0 * math.cos(2.0 * math.pi * freq / SR)
    s1 = s2 = 0.0
    for x in seg:
        s0 = x + k * s1 - s2
        s2, s1 = s1, s0
    power = s1 * s1 + s2 * s2 - k * s1 * s2
    amp = 2.0 * math.sqrt(max(power, 0.0)) / max(n, 1)
    return 20.0 * math.log10(max(amp, 1e-9))


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg not found on PATH")
class AudioGraphTests(unittest.TestCase):
    def assertRendered(self, proc, samples, plan):
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
        self.assertAlmostEqual(len(samples) / SR, plan["total_dur"], delta=0.05)

    def test_single_voiceover_without_bgm(self):
        proc, samples, plan = render_audio(make_cfg(1, bgm=False))
        self.assertRendered(proc, samples, plan)
        self.assertNotIn("vox_sc", plan["filter_complex"])
        self.assertGreater(tone_db(samples, 1.2, 1.9, 1000), -30)

    def test_multiple_voiceovers_without_bgm(self):
        proc, samples, plan = render_audio(make_cfg(2, bgm=False))
        self.assertRendered(proc, samples, plan)
        self.assertNotIn("vox_sc", plan["filter_complex"])
        self.assertGreater(tone_db(samples, 1.2, 1.9, 1000), -30)
        self.assertGreater(tone_db(samples, 3.2, 3.9, 1000), -30)

    def test_voiceover_and_sfx_without_bgm(self):
        proc, samples, plan = render_audio(make_cfg(1, bgm=False, sfx=True))
        self.assertRendered(proc, samples, plan)
        self.assertNotIn("vox_sc", plan["filter_complex"])
        self.assertGreater(tone_db(samples, 2.5, 2.8, 3000), -35)

    def test_bgm_without_voiceover(self):
        proc, samples, plan = render_audio(make_cfg(0, bgm=True))
        self.assertRendered(proc, samples, plan)
        self.assertNotIn("sidechaincompress", plan["filter_complex"])
        self.assertGreater(tone_db(samples, 1.2, 1.9, 220), -35)

    def test_voiceover_with_bgm_still_ducks(self):
        proc, samples, plan = render_audio(make_cfg(2, bgm=True))
        self.assertRendered(proc, samples, plan)
        fc = plan["filter_complex"]
        self.assertIn("asplit=2[vox_sc][vox_main]", fc)
        self.assertIn("[bgm_env][vox_sc]sidechaincompress", fc)
        quiet = tone_db(samples, 4.6, 5.3, 220)  # no voiceover here
        for t0 in (1.2, 3.2):  # inside voiceover 1 and 2
            ducked = tone_db(samples, t0, t0 + 0.7, 220)
            self.assertGreaterEqual(quiet - ducked, 3.0, f"BGM not ducked at {t0}s: quiet={quiet:.1f} ducked={ducked:.1f}")


if __name__ == "__main__":
    unittest.main()
