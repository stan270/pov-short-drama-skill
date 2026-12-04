#!/usr/bin/env python3
"""
Portable JSON-driven FFmpeg composer for vertical (9:16) first-person POV short dramas.
Supports dynamic trim windows, push-in / punch-in motion, 5-tier transitions
(fade, warm light-leak fadewhite, fadeblack, hard cut), procedural Foley SFX,
BGM piecewise volume keyframes with voiceover sidechain ducking, top-left stamps,
bottom captions, ending cliffhanger card, and vertical cover generation.
"""

import argparse
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def find_font(candidates, override=None):
    if override and Path(override).exists():
        return str(override)
    for path in candidates:
        if Path(path).exists():
            return str(path)
    return None


def resolve_fonts(font_cfg):
    cfg = font_cfg or {}
    sans = find_font([
        r"C:\Windows\Fonts\msyhl.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Light.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ], cfg.get("sans"))
    sans_bold = find_font([
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    ], cfg.get("sans_bold")) or sans
    song = find_font([
        r"C:\Windows\Fonts\STSONG.TTF",
        r"C:\Windows\Fonts\simsun.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    ], cfg.get("song")) or sans
    title = find_font([
        r"C:\Windows\Fonts\STZHONGS.TTF",
        r"C:\Windows\Fonts\STSONG.TTF",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc",
    ], cfg.get("title")) or song
    return {"sans": sans, "sans_bold": sans_bold, "song": song, "title": title}


def load_font(path, size):
    if path and Path(path).exists():
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def run_cmd(cmd):
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stdout}")
    return proc.stdout


def text_width_tracked(draw, text, font, tracking):
    total = 0
    for idx, ch in enumerate(text):
        bbox = draw.textbbox((0, 0), ch, font=font)
        total += bbox[2] - bbox[0]
        if idx < len(text) - 1:
            total += tracking
    return total


def draw_tracked(draw, x, y, text, font, fill, tracking):
    cx = x
    for idx, ch in enumerate(text):
        draw.text((cx, y), ch, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), ch, font=font)
        cx += (bbox[2] - bbox[0]) + (tracking if idx < len(text) - 1 else 0)


def make_caption_png(
    text,
    out_path,
    font_path,
    w,
    h,
    y_pos=1065,
    font_size=36,
    tracking=3,
    color=(255, 255, 255, 248),
    speaker_label=None,
    speaker_font_path=None,
    speaker_color=(246, 212, 148, 245),
):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    font = load_font(font_path, font_size)
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    tw = text_width_tracked(sd, text, font, tracking)
    x = (w - tw) // 2
    f_sp = None
    sp_x = 0
    if speaker_label:
        f_sp = load_font(speaker_font_path or font_path, 18)
        sp_tw = text_width_tracked(sd, speaker_label, f_sp, 3)
        sp_x = (w - sp_tw) // 2
        draw_tracked(sd, sp_x, y_pos - 28 + 2, speaker_label, f_sp, (16, 14, 12, 200), 3)
    draw_tracked(sd, x, y_pos + 2, text, font, (16, 14, 12, 195), tracking)
    shadow = shadow.filter(ImageFilter.GaussianBlur(3.5))
    img = Image.alpha_composite(img, shadow)
    draw = ImageDraw.Draw(img)
    if speaker_label:
        draw_tracked(draw, sp_x, y_pos - 28, speaker_label, f_sp, tuple(speaker_color), 3)
    draw_tracked(draw, x, y_pos, text, font, tuple(color), tracking)
    img.save(out_path)


def make_stamp_png(time_txt, loc_txt, out_path, fonts, w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    f_time = load_font(fonts["sans"], 28)
    f_loc = load_font(fonts["song"], 20)
    x, y = 42, 70
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    draw_tracked(sd, x, y + 1, time_txt, f_time, (16, 14, 12, 230), 1)
    sd.line([(x, y + 38), (x + 48, y + 38)], fill=(16, 14, 12, 210), width=2)
    draw_tracked(sd, x, y + 46, loc_txt, f_loc, (16, 14, 12, 230), 2)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4.0))
    img = Image.alpha_composite(img, shadow)
    draw = ImageDraw.Draw(img)
    draw_tracked(draw, x, y, time_txt, f_time, (255, 252, 246, 245), 1)
    draw.line([(x, y + 38), (x + 48, y + 38)], fill=(246, 212, 148, 225), width=2)
    draw_tracked(draw, x, y + 46, loc_txt, f_loc, (245, 238, 226, 230), 2)
    img.save(out_path)


def make_light_leak_png(out_path, w, h):
    img = Image.new("RGBA", (w, h), (255, 228, 175, 0))
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.ellipse((-180, -120, w + 160, h - 180), fill=(255, 228, 175, 170))
    draw.ellipse((-60, 140, w + 240, h + 120), fill=(255, 212, 142, 115))
    overlay = overlay.filter(ImageFilter.GaussianBlur(95))
    img = Image.alpha_composite(img, overlay)
    img.save(out_path)


def make_ending_card_png(card_cfg, out_path, fonts, w, h):
    img = Image.new("RGBA", (w, h), (14, 15, 20, 255))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((110, 340, w - 110, 860), fill=(196, 132, 68, 42))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)
    f_label = load_font(fonts["song"], 24)
    f_num = load_font(fonts["sans_bold"], 64)
    f_hook = load_font(fonts["title"], 32)
    f_foot = load_font(fonts["song"], 20)

    def center_tracked(y_pos, txt, font, fill, tracking):
        if not txt:
            return
        tw = text_width_tracked(draw, txt, font, tracking)
        draw_tracked(draw, (w - tw) // 2, y_pos, txt, font, fill, tracking)

    draw.line([(w // 2 - 42, 462), (w // 2 + 42, 462)], fill=(232, 184, 110, 140), width=1)
    center_tracked(485, card_cfg.get("label", ""), f_label, (232, 188, 120, 235), 4)
    center_tracked(532, card_cfg.get("hero", ""), f_num, (255, 244, 222, 252), 4)
    draw.line([(w // 2 - 28, 636), (w // 2 + 28, 636)], fill=(232, 184, 110, 120), width=1)
    center_tracked(662, card_cfg.get("hook", ""), f_hook, (246, 242, 235, 245), 3)
    center_tracked(742, card_cfg.get("footer", ""), f_foot, (165, 160, 154, 215), 3)
    img.convert("RGB").save(out_path, quality=95)


def make_cover_jpg(cover_cfg, out_path, fonts, w, h):
    base = Image.open(cover_cfg["source_image"]).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(int(h * 0.58), h):
        alpha = int(170 * (max(0.0, (y - h * 0.58)) / (h * 0.42)) ** 1.35)
        gd.line([(0, y), (w, y)], fill=(14, 12, 10, alpha))
    for y in range(0, 190):
        alpha = int(90 * (1.0 - y / 190.0))
        gd.line([(0, y), (w, y)], fill=(14, 12, 10, alpha))
    base = Image.alpha_composite(base, grad)

    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    f_tag = load_font(fonts["song"], 22)
    f_title = load_font(fonts["title"], 62)
    f_sub = load_font(fonts["sans"], 27)

    tag_txt = cover_cfg.get("top_tag", "")
    top_tag_y = int(cover_cfg.get("top_tag_y", 36))
    title_txt = cover_cfg.get("title", "")
    sub_txt = cover_cfg.get("subtitle", "")

    tw_tag = text_width_tracked(sd, tag_txt, f_tag, 3)
    tw_title = text_width_tracked(sd, title_txt, f_title, 6)
    tw_sub = text_width_tracked(sd, sub_txt, f_sub, 2)

    if tag_txt:
        draw_tracked(sd, (w - tw_tag) // 2, top_tag_y + 2, tag_txt, f_tag, (12, 10, 8, 220), 3)
    if title_txt:
        draw_tracked(sd, (w - tw_title) // 2, 1015 + 4, title_txt, f_title, (12, 10, 8, 215), 6)
    if sub_txt:
        draw_tracked(sd, (w - tw_sub) // 2, 1105 + 2, sub_txt, f_sub, (12, 10, 8, 205), 2)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4.0))
    base = Image.alpha_composite(base, shadow)

    draw = ImageDraw.Draw(base)
    if tag_txt:
        draw_tracked(draw, (w - tw_tag) // 2, top_tag_y, tag_txt, f_tag, (250, 232, 198, 245), 3)
    if title_txt:
        draw_tracked(draw, (w - tw_title) // 2, 1015, title_txt, f_title, (255, 250, 240, 252), 6)
        draw.line([(w // 2 - 44, 1094), (w // 2 + 44, 1094)], fill=(246, 212, 148, 220), width=2)
    if sub_txt:
        draw_tracked(draw, (w - tw_sub) // 2, 1105, sub_txt, f_sub, (245, 238, 228, 235), 2)
    base.convert("RGB").save(out_path, quality=95)


def write_wav_mono(path, samples, sr=44100):
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for sample in samples:
            clamped = max(-1.0, min(1.0, sample))
            frames += struct.pack("<h", int(clamped * 32767))
        wf.writeframes(bytes(frames))


def synth_frame_tap(path, sr=44100):
    rng = random.Random(42)
    dur = 0.42
    n = int(sr * dur)
    samples = [0.0] * n
    for t0, amp, f0 in [(0.02, 0.72, 155.0), (0.145, 0.45, 175.0)]:
        i0 = int(t0 * sr)
        for k in range(int(0.14 * sr)):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            env = math.exp(-dt * 42.0)
            body = math.sin(2 * math.pi * f0 * dt) * math.exp(-dt * 28.0)
            wood = 0.45 * math.sin(2 * math.pi * (f0 * 2.15) * dt) * math.exp(-dt * 55.0)
            noise = rng.uniform(-1.0, 1.0) * 0.25 * math.exp(-dt * 95.0)
            samples[idx] += amp * (0.65 * body * env + wood + noise)
    write_wav_mono(path, samples, sr)


def synth_lamp_switch(path, sr=44100):
    rng = random.Random(99)
    dur = 0.28
    n = int(sr * dur)
    samples = [0.0] * n
    lp = 0.0
    for t0, amp, f0 in [(0.015, 0.65, 920.0), (0.068, 0.92, 1380.0)]:
        i0 = int(t0 * sr)
        for k in range(int(0.032 * sr)):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            noise = rng.uniform(-1.0, 1.0)
            lp = 0.55 * lp + 0.45 * noise
            transient = (noise - lp) * math.exp(-dt * 260.0)
            brass_ring = 0.28 * math.sin(2 * math.pi * f0 * dt) * math.exp(-dt * 190.0)
            samples[idx] += amp * (0.75 * transient + brass_ring)
    write_wav_mono(path, samples, sr)


def synth_skateboard_stop(path, sr=44100):
    """Synthesize approaching longboard pavement roll, brake scrape, and wood tail tap."""
    rng = random.Random(205)
    dur = 1.35
    n = int(sr * dur)
    samples = [0.0] * n
    lp1 = 0.0
    lp2 = 0.0
    roll_end = int(0.96 * sr)
    for idx in range(roll_end):
        t = idx / sr
        approach = 0.22 + 0.78 * ((t / 0.96) ** 1.7)
        noise = rng.uniform(-1.0, 1.0)
        lp1 = 0.86 * lp1 + 0.14 * noise
        lp2 = 0.93 * lp2 + 0.07 * lp1
        rumble = lp2 * 2.4 + 0.18 * math.sin(2 * math.pi * 68.0 * t)
        samples[idx] += approach * 0.48 * rumble
    for jt in (0.18, 0.41, 0.63, 0.83):
        i0 = int(jt * sr)
        for k in range(int(0.035 * sr)):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            bump = math.sin(2 * math.pi * 125.0 * dt) * math.exp(-dt * 110.0)
            samples[idx] += (0.28 + 0.35 * jt) * bump
    scrape_lp = 0.0
    s0 = int(0.94 * sr)
    s_len = int(0.20 * sr)
    for k in range(s_len):
        idx = s0 + k
        if idx >= n:
            break
        dt = k / sr
        env = math.sin(math.pi * k / s_len) * math.exp(-dt * 6.5)
        noise = rng.uniform(-1.0, 1.0)
        scrape_lp = 0.62 * scrape_lp + 0.38 * noise
        grit = (noise - scrape_lp) * 1.45 + 0.22 * math.sin(2 * math.pi * 1950.0 * dt)
        samples[idx] += 0.62 * env * grit
    t0 = int(1.12 * sr)
    for k in range(int(0.16 * sr)):
        idx = t0 + k
        if idx >= n:
            break
        dt = k / sr
        wood = 0.72 * math.sin(2 * math.pi * 182.0 * dt) * math.exp(-dt * 36.0)
        knock = 0.36 * math.sin(2 * math.pi * 395.0 * dt) * math.exp(-dt * 68.0)
        tick = 0.20 * rng.uniform(-1.0, 1.0) * math.exp(-dt * 140.0)
        samples[idx] += 0.78 * (wood + knock + tick)
    peak = max((abs(s) for s in samples), default=0.0)
    if peak > 0.88:
        scale = 0.88 / peak
        samples = [s * scale for s in samples]
    write_wav_mono(path, samples, sr)


def build_volume_expr(keyframes):
    if not keyframes:
        return "0.42"
    pts = sorted([(float(t), float(v)) for t, v in keyframes], key=lambda x: x[0])
    if len(pts) == 1:
        return f"{pts[0][1]:.4f}"

    def build_seg(idx):
        if idx >= len(pts) - 1:
            return f"{pts[-1][1]:.4f}"
        t0, v0 = pts[idx]
        t1, v1 = pts[idx + 1]
        dt = max(1e-4, t1 - t0)
        if abs(v1 - v0) < 1e-6:
            seg = f"{v0:.4f}"
        else:
            dv = v1 - v0
            seg = f"{v0:.4f}+({dv:.4f})*((t-{t0:.3f})/{dt:.4f})"
        return f"if(lt(t,{t1:.3f}),{seg},{build_seg(idx + 1)})"

    if pts[0][0] > 0.0:
        return f"if(lt(t,{pts[0][0]:.3f}),{pts[0][1]:.4f},{build_seg(0)})"
    return build_seg(0)


def build_pipeline(cfg, assets_dir, dry_run=False):
    out_cfg = cfg["output"]
    w = int(out_cfg.get("width", 720))
    h = int(out_cfg.get("height", 1280))
    fps = int(out_cfg.get("fps", 24))
    crf = int(out_cfg.get("crf", 18))
    shots = cfg["shots"]
    if not shots:
        raise ValueError("Config 'shots' list must not be empty.")

    fonts = resolve_fonts(cfg.get("fonts"))
    speakers = cfg.get("speakers") or {}
    ending_card = cfg.get("ending_card")
    stamps = cfg.get("stamps", [])
    captions = cfg.get("captions", [])
    voiceovers = cfg.get("voiceovers", [])
    sfx_list = cfg.get("sfx", [])
    bgm_cfg = cfg.get("bgm")
    cover_cfg = cfg.get("cover")

    # Compute timeline offsets across shots
    timeline = []
    leak_windows = []
    whip_windows = []
    cur_end = 0.0
    for idx, shot in enumerate(shots):
        t_start = float(shot["trim_start"])
        t_end = float(shot["trim_end"])
        dur = round(t_end - t_start, 4)
        if dur <= 0:
            raise ValueError(f"Shot {idx + 1} trim_end ({t_end}) must exceed trim_start ({t_start}).")
        t_in = shot.get("transition_in") or {"type": "none", "duration": 0.0}
        ttype = t_in.get("type", "none")
        tdur = float(t_in.get("duration", 0.0))
        xfade_type = {"whip_right": "slideleft", "whip_left": "slideright"}.get(ttype, ttype)
        if idx == 0 or ttype in ("none", "hard", "seamless") or tdur <= 0:
            offset = round(cur_end, 4)
            cur_end = round(cur_end + dur, 4)
        else:
            offset = round(cur_end - tdur, 4)
            if t_in.get("light_leak"):
                leak_windows.append((offset, round(offset + tdur, 4)))
            if ttype in ("whip_right", "whip_left") and t_in.get("motion_blur", True):
                whip_windows.append((offset, round(offset + tdur, 4), int(t_in.get("blur_x", 22))))
            cur_end = round(offset + dur, 4)
        timeline.append({
            "idx": idx,
            "dur": dur,
            "offset": offset,
            "ttype": ttype,
            "xfade_type": xfade_type,
            "tdur": tdur,
        })

    end_offset = None
    end_dur = 0.0
    if ending_card:
        end_dur = float(ending_card.get("duration", 2.7))
        ed_trans = float(ending_card.get("transition_duration", 0.15))
        if ed_trans > 0:
            end_offset = round(cur_end - ed_trans, 4)
            total_dur = round(end_offset + end_dur, 4)
        else:
            end_offset = round(cur_end, 4)
            total_dur = round(cur_end + end_dur, 4)
    else:
        total_dur = round(cur_end, 4)

    # Generate overlays & procedural Foley when not in dry-run
    end_mp4_path = assets_dir / "ending_card.mp4"
    leak_png_path = assets_dir / "light_leak.png"
    stamp_paths = [assets_dir / f"stamp_{i}.png" for i in range(len(stamps))]
    cap_paths = [assets_dir / f"cap_{i}.png" for i in range(len(captions))]
    sfx_paths = []
    for i, sfx in enumerate(sfx_list):
        preset = sfx.get("preset", "custom")
        if preset in ("frame_tap", "lamp_switch", "skateboard_stop"):
            sfx_paths.append(assets_dir / f"sfx_{i}_{preset}.wav")
        else:
            sfx_paths.append(Path(sfx["file"]))

    if not dry_run:
        assets_dir.mkdir(parents=True, exist_ok=True)
        Path(out_cfg["video"]).parent.mkdir(parents=True, exist_ok=True)
        if leak_windows:
            make_light_leak_png(leak_png_path, w, h)
        for idx, st in enumerate(stamps):
            make_stamp_png(st["time"], st["location"], stamp_paths[idx], fonts, w, h)
        for idx, cp in enumerate(captions):
            sp = speakers.get(cp.get("speaker"), {}) if cp.get("speaker") else {}
            cap_color = tuple(cp.get("color") or sp.get("color") or (255, 255, 255, 248))
            show_sp = cp.get("show_speaker", sp.get("show_label", False))
            sp_label = (sp.get("label") or cp.get("speaker")) if show_sp else None
            sp_accent = tuple(cp.get("speaker_color") or sp.get("accent") or (246, 212, 148, 245))
            make_caption_png(
                cp["text"],
                cap_paths[idx],
                fonts["sans"],
                w,
                h,
                y_pos=int(cp.get("y", 1065)),
                font_size=int(cp.get("size", 36)),
                tracking=int(cp.get("tracking", 3)),
                color=cap_color,
                speaker_label=sp_label,
                speaker_font_path=fonts["song"],
                speaker_color=sp_accent,
            )
        if ending_card:
            end_png_path = assets_dir / "ending_card.png"
            make_ending_card_png(ending_card, end_png_path, fonts, w, h)
            run_cmd([
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-t", f"{end_dur:.3f}", "-i", str(end_png_path),
                "-vf", f"fps={fps},format=yuv420p",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(end_mp4_path),
            ])
        for i, sfx in enumerate(sfx_list):
            preset = sfx.get("preset", "custom")
            if preset == "frame_tap":
                synth_frame_tap(sfx_paths[i])
            elif preset == "lamp_switch":
                synth_lamp_switch(sfx_paths[i])
            elif preset == "skateboard_stop":
                synth_skateboard_stop(sfx_paths[i])
        if cover_cfg and out_cfg.get("cover"):
            Path(out_cfg["cover"]).parent.mkdir(parents=True, exist_ok=True)
            make_cover_jpg(cover_cfg, out_cfg["cover"], fonts, w, h)

    # Assemble FFmpeg inputs & filter_complex
    inputs = []
    next_in = 0
    shot_in_idxs = []
    for shot in shots:
        inputs += ["-i", str(shot["file"])]
        shot_in_idxs.append(next_in)
        next_in += 1

    end_in_idx = None
    if ending_card:
        inputs += ["-i", str(end_mp4_path)]
        end_in_idx = next_in
        next_in += 1

    leak_in_idx = None
    if leak_windows:
        inputs += ["-loop", "1", "-t", f"{total_dur:.3f}", "-i", str(leak_png_path)]
        leak_in_idx = next_in
        next_in += 1

    stamp_in_idxs = []
    for p in stamp_paths:
        inputs += ["-loop", "1", "-t", f"{total_dur:.3f}", "-i", str(p)]
        stamp_in_idxs.append(next_in)
        next_in += 1

    cap_in_idxs = []
    for p in cap_paths:
        inputs += ["-loop", "1", "-t", f"{total_dur:.3f}", "-i", str(p)]
        cap_in_idxs.append(next_in)
        next_in += 1

    bgm_in_idx = None
    if bgm_cfg and bgm_cfg.get("file"):
        inputs += ["-i", str(bgm_cfg["file"])]
        bgm_in_idx = next_in
        next_in += 1

    vox_in_idxs = []
    for vx in voiceovers:
        inputs += ["-i", str(vx["file"])]
        vox_in_idxs.append(next_in)
        next_in += 1

    sfx_in_idxs = []
    for p in sfx_paths:
        inputs += ["-i", str(p)]
        sfx_in_idxs.append(next_in)
        next_in += 1

    fc = []
    for idx, shot in enumerate(shots):
        dur = timeline[idx]["dur"]
        t0 = float(shot["trim_start"])
        t1 = float(shot["trim_end"])
        chain = [f"[{shot_in_idxs[idx]}:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,fps={fps}"]
        push = shot.get("push_in")
        punch = shot.get("punch_in")
        if push:
            sc = float(push.get("scale", 0.04))
            last_s = float(push.get("last_seconds", 1.2))
            push_st = max(0.0, dur - last_s)
            chain.append(
                f"scale=w='trunc({w}*(1+{sc:.4f}*min(1,max(0,(t-{push_st:.3f})/{last_s:.3f})))/2)*2':"
                f"h='trunc({h}*(1+{sc:.4f}*min(1,max(0,(t-{push_st:.3f})/{last_s:.3f})))/2)*2':eval=frame"
            )
            chain.append(f"crop={w}:{h}:(iw-{w})/2:(ih-{h})/2")
        elif punch and float(punch) > 1.0:
            pw = int(round(w * float(punch) / 2.0) * 2)
            ph = int(round(h * float(punch) / 2.0) * 2)
            chain.append(f"scale={pw}:{ph},crop={w}:{h}:{(pw - w) // 2}:{(ph - h) // 2}")
        else:
            chain.append(f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}")
        chain.append(f"setsar=1,settb=AVTB,format=yuv420p[v{idx}]")
        fc.append(",".join(chain))

    v_cur = "v0"
    for info in timeline[1:]:
        i = info["idx"]
        if info["ttype"] in ("none", "hard", "seamless") or info["tdur"] <= 0:
            fc.append(f"[{v_cur}][v{i}]concat=n=2:v=1:a=0,settb=AVTB[vm{i}]")
        else:
            fc.append(
                f"[{v_cur}][v{i}]xfade=transition={info['xfade_type']}:"
                f"duration={info['tdur']:.3f}:offset={info['offset']:.3f}[vm{i}]"
            )
        v_cur = f"vm{i}"

    if ending_card:
        fc.append(f"[{end_in_idx}:v]setpts=PTS-STARTPTS,fps={fps},setsar=1,settb=AVTB,format=yuv420p[vend]")
        ed_trans = float(ending_card.get("transition_duration", 0.15))
        if ed_trans > 0:
            fc.append(
                f"[{v_cur}][vend]xfade=transition=fadeblack:"
                f"duration={ed_trans:.3f}:offset={end_offset:.3f}[vbase]"
            )
        else:
            fc.append(f"[{v_cur}][vend]concat=n=2:v=1:a=0,settb=AVTB[vbase]")
        v_cur = "vbase"

    for li, (st, en) in enumerate(leak_windows):
        mid_dur = en - st
        in_d = round(mid_dur * 0.43, 3)
        out_st = round(st + mid_dur * 0.57, 3)
        out_d = round(mid_dur * 0.50, 3)
        fc.append(
            f"[{leak_in_idx}:v]format=rgba,fade=t=in:st={st:.3f}:d={in_d:.3f}:alpha=1,"
            f"fade=t=out:st={out_st:.3f}:d={out_d:.3f}:alpha=1[lk{li}]"
        )
        nxt = f"vlk{li}"
        fc.append(f"[{v_cur}][lk{li}]overlay=0:0:enable='between(t,{st:.3f},{en + 0.03:.3f})'[{nxt}]")
        v_cur = nxt

    for wi, (st, en, bx) in enumerate(whip_windows):
        nxt = f"vwh{wi}"
        fc.append(
            f"[{v_cur}]avgblur=sizeX={bx}:sizeY=1:enable='between(t,{st:.3f},{en:.3f})'[{nxt}]"
        )
        v_cur = nxt

    for si, st in enumerate(stamps):
        s0, s1 = float(st["start"]), float(st["end"])
        fc.append(
            f"[{stamp_in_idxs[si]}:v]format=rgba,fade=t=in:st={s0:.3f}:d=0.22:alpha=1,"
            f"fade=t=out:st={max(s0, s1 - 0.20):.3f}:d=0.20:alpha=1[st{si}]"
        )
        nxt = f"vst{si}"
        fc.append(f"[{v_cur}][st{si}]overlay=0:0:enable='between(t,{s0:.3f},{s1:.3f})'[{nxt}]")
        v_cur = nxt

    for ci, cp in enumerate(captions):
        c0, c1 = float(cp["start"]), float(cp["end"])
        fc.append(
            f"[{cap_in_idxs[ci]}:v]format=rgba,fade=t=in:st={c0:.3f}:d=0.14:alpha=1,"
            f"fade=t=out:st={max(c0, c1 - 0.14):.3f}:d=0.14:alpha=1[cp{ci}]"
        )
        nxt = f"vcp{ci}"
        fc.append(f"[{v_cur}][cp{ci}]overlay=0:0:enable='between(t,{c0:.3f},{c1:.3f})'[{nxt}]")
        v_cur = nxt

    fade_out_st = max(0.0, total_dur - 0.60)
    fc.append(f"[{v_cur}]fade=t=in:st=0:d=0.20,fade=t=out:st={fade_out_st:.3f}:d=0.60,format=yuv420p[vout]")

    # Audio graph (raw AI clip audio streams are intentionally excluded)
    mix_sources = []
    has_vox = len(voiceovers) > 0
    # Split voiceover into a sidechain copy only when there is a BGM to duck;
    # otherwise [vox_sc] would be left unconnected and FFmpeg refuses the graph.
    duck_bgm = has_vox and bgm_in_idx is not None
    vox_tail = ",asplit=2[vox_sc][vox_main]" if duck_bgm else "[vox_main]"
    if has_vox:
        vx_labels = []
        for vi, vx in enumerate(voiceovers):
            ms = int(round(float(vx["start"]) * 1000))
            vol = float(vx.get("volume", 1.18))
            fc.append(
                f"[{vox_in_idxs[vi]}:a]aresample=44100,aformat=channel_layouts=stereo,"
                f"volume={vol:.3f},adelay={ms}|{ms}[vx{vi}]"
            )
            vx_labels.append(f"[vx{vi}]")
        if len(vx_labels) == 1:
            fc.append(f"{vx_labels[0]}apad=whole_dur={total_dur:.3f}{vox_tail}")
        else:
            fc.append(
                f"{''.join(vx_labels)}amix=inputs={len(vx_labels)}:normalize=0,"
                f"apad=whole_dur={total_dur:.3f}{vox_tail}"
            )
        mix_sources.append("[vox_main]")

    if sfx_list:
        sx_labels = []
        for xi, sfx in enumerate(sfx_list):
            ms = int(round(float(sfx["start"]) * 1000))
            vol = float(sfx.get("volume", 0.85))
            fc.append(
                f"[{sfx_in_idxs[xi]}:a]aresample=44100,aformat=channel_layouts=stereo,"
                f"volume={vol:.3f},adelay={ms}|{ms}[sx{xi}]"
            )
            sx_labels.append(f"[sx{xi}]")
        if len(sx_labels) == 1:
            fc.append(f"{sx_labels[0]}apad=whole_dur={total_dur:.3f}[sfxmix]")
        else:
            fc.append(
                f"{''.join(sx_labels)}amix=inputs={len(sx_labels)}:normalize=0,"
                f"apad=whole_dur={total_dur:.3f}[sfxmix]"
            )
        mix_sources.append("[sfxmix]")

    if bgm_in_idx is not None:
        bgm_st = float(bgm_cfg.get("trim_start", 0.0))
        bgm_en = bgm_st + total_dur
        vol_expr = build_volume_expr(bgm_cfg.get("volume_keyframes"))
        fc.append(
            f"[{bgm_in_idx}:a]atrim={bgm_st:.3f}:{bgm_en:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=44100,aformat=channel_layouts=stereo,volume='{vol_expr}':eval=frame[bgm_env]"
        )
        if duck_bgm:
            duck = bgm_cfg.get("ducking") or {}
            th = float(duck.get("threshold", 0.025))
            ratio = float(duck.get("ratio", 3.5))
            att = float(duck.get("attack", 40))
            rel = float(duck.get("release", 350))
            fc.append(
                f"[bgm_env][vox_sc]sidechaincompress=threshold={th}:ratio={ratio}:attack={att}:release={rel}:makeup=1[bgm_final]"
            )
            mix_sources.append("[bgm_final]")
        else:
            mix_sources.append("[bgm_env]")

    if not mix_sources:
        fc.append(f"anullsrc=channel_layout=stereo:sample_rate=44100:d={total_dur:.3f}[aout]")
    elif len(mix_sources) == 1:
        fc.append(f"{mix_sources[0]}alimiter=limit=0.92,afade=t=out:st={fade_out_st:.3f}:d=0.60[aout]")
    else:
        fc.append(
            f"{''.join(mix_sources)}amix=inputs={len(mix_sources)}:normalize=0,"
            f"alimiter=limit=0.92,afade=t=out:st={fade_out_st:.3f}:d=0.60[aout]"
        )

    cmd = ["ffmpeg", "-y", "-v", "warning"] + inputs + [
        "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        str(out_cfg["video"]),
    ]
    return {
        "cmd": cmd,
        "filter_complex": ";\n".join(fc),
        "total_dur": total_dur,
        "timeline": timeline,
        "leak_windows": leak_windows,
        "whip_windows": whip_windows,
        "end_offset": end_offset,
        "fonts": fonts,
    }


def main():
    parser = argparse.ArgumentParser(description="Compose a 9:16 POV short drama episode with FFmpeg.")
    parser.add_argument("--config", required=True, help="Path to episode JSON config file")
    parser.add_argument("--dry-run", action="store_true", help="Validate config and print timeline/filtergraph only")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    assets_dir = Path(cfg["output"].get("work_dir") or (Path(cfg["output"]["video"]).parent / "_compose_assets"))
    plan = build_pipeline(cfg, assets_dir, dry_run=args.dry_run)

    print(f"Target Duration: {plan['total_dur']:.3f}s | Fonts: {plan['fonts']}")
    for info in plan["timeline"]:
        print(
            f"  Shot {info['idx'] + 1}: dur={info['dur']:.2f}s | "
            f"in_type={info['ttype']}({info['tdur']:.2f}s) | offset={info['offset']:.2f}s"
        )
    if plan["end_offset"] is not None:
        print(f"  Ending Card offset={plan['end_offset']:.2f}s")
    if plan["leak_windows"]:
        print(f"  Light-leak windows: {plan['leak_windows']}")
    if plan["whip_windows"]:
        print(f"  Whip-pan windows: {plan['whip_windows']}")
    tagged_vox = [vx for vx in cfg.get("voiceovers", []) if vx.get("speaker")]
    if tagged_vox:
        summary = ", ".join(f"{vx['speaker']}@{float(vx['start']):.2f}s" for vx in tagged_vox)
        print(f"  Voiceover speakers: {summary}")

    if args.dry_run:
        print("\n--- DRY RUN FILTER COMPLEX ---")
        print(plan["filter_complex"])
        return

    assert shutil.which("ffmpeg"), "ffmpeg not found on PATH"
    run_cmd(plan["cmd"])
    print("COMPOSED:", cfg["output"]["video"])
    if cfg.get("cover") and cfg["output"].get("cover"):
        print("COVER:", cfg["output"]["cover"])


if __name__ == "__main__":
    main()
