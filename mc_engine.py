# -*- coding: utf-8 -*-
import asyncio
import math
import os
import random
import wave
import numpy as np
import pygame

try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False

W, H = 1920, 1080
SR = 22050
BITRATE = "10000k"

C_BG = (14, 18, 44)
C_SKY_TOP = (72, 182, 248)
C_SKY_BOT = (188, 236, 255)
C_PANEL = (18, 24, 56)
C_CYAN = (48, 224, 248)
C_ICE = (196, 246, 255)
C_GOLD = (255, 214, 72)
C_AMBER = (255, 146, 56)
C_CORAL = (255, 92, 114)
C_RED = (255, 68, 92)
C_GREEN = (72, 228, 152)
C_LEAF = (64, 196, 118)
C_PURPLE = (168, 108, 255)
C_WHITE = (252, 252, 255)
C_CREAM = (255, 246, 224)
C_DIM = (164, 178, 220)
C_GRID = (36, 48, 96)
C_WATER = (42, 168, 248)

PARTS_TIMELINE = [
    (1, "P1 • BLOCK WORLD"),
    (2, "P2 • FLYING CITIES"),
    (3, "P3 • BUILDERS"),
    (4, "P4 • FLOOD"),
    (5, "P5 • REDSTONE & MLG"),
    (6, "P6 • YEAR 500"),
]

_CACHE = {}


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def col_rgb(r, g, b):
    return (
        int(max(0, min(255, round(r)))),
        int(max(0, min(255, round(g)))),
        int(max(0, min(255, round(b)))),
    )


def lerp(a, b, t):
    return a + (b - a) * clamp(t)


def lerp_raw(a, b, t):
    return a + (b - a) * t


def lerp_col(c1, c2, t):
    k = clamp(t)
    return col_rgb(
        c1[0] + (c2[0] - c1[0]) * k,
        c1[1] + (c2[1] - c1[1]) * k,
        c1[2] + (c2[2] - c1[2]) * k,
    )


def ease_out(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_out_back(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def init_fonts():
    return {
        "huge": pygame.font.SysFont("arial", 64, bold=True),
        "big": pygame.font.SysFont("arial", 42, bold=True),
        "era": pygame.font.SysFont("arial", 25, bold=True),
        "head": pygame.font.SysFont("arial", 30, bold=True),
        "sub": pygame.font.SysFont("arial", 29, bold=True),
        "hud": pygame.font.SysFont("arial", 21, bold=True),
        "small": pygame.font.SysFont("arial", 16, bold=True),
    }


def draw_centered(surf, font, text, color, cx, cy):
    s = font.render(str(text), True, col_rgb(*color[:3]))
    surf.blit(s, (int(cx - s.get_width() // 2), int(cy - s.get_height() // 2)))
    return s


def wrap_lines(text, font, max_w):
    words = str(text).split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def get_glow(radius, rgb, alpha=110):
    r = max(6, int(radius))
    a_safe = int(clamp(alpha, 0, 255))
    c_safe = col_rgb(*rgb[:3])
    k = ("mc_glow", r, c_safe, a_safe)
    if k in _CACHE:
        return _CACHE[k]
    s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    steps = max(10, min(20, r // 8))
    for i in range(steps, 0, -1):
        ratio = i / steps
        a = int(clamp(a_safe * ((1.0 - ratio) ** 1.85), 0, 255))
        pygame.draw.circle(s, (*c_safe, a), (r, r), max(1, int(r * ratio)))
    _CACHE[k] = s
    return s


def get_backdrop(theme="day"):
    k = ("mc_bg", theme)
    if k in _CACHE:
        return _CACHE[k]
    s = pygame.Surface((W, H))
    palettes = {
        "day": ((68, 178, 248), (192, 238, 255)),
        "sunset": ((62, 46, 118), (248, 152, 98)),
        "night": ((12, 16, 46), (26, 36, 84)),
        "lab": ((14, 18, 48), (28, 34, 78)),
        "alert": ((38, 14, 42), (72, 20, 48)),
        "ocean": ((14, 52, 108), (32, 128, 198)),
    }
    top_c, bot_c = palettes.get(theme, palettes["day"])
    for y in range(0, H, 4):
        pygame.draw.rect(s, lerp_col(top_c, bot_c, y / float(H)), (0, y, W, 4))
    _CACHE[k] = s
    return s


def apply_smooth_camera(src_surf, dst_surf, zoom=1.0, focus_x=W * 0.5, focus_y=H * 0.5):
    sw, sh = src_surf.get_size()
    z = max(1.0, float(zoom))
    if abs(z - 1.0) < 0.002 and sw == W and sh == H:
        dst_surf.blit(src_surf, (0, 0))
        return
    sx_r, sy_r = sw / float(W), sh / float(H)
    crop_w = max(320, int(round(sw / z)))
    crop_h = max(180, int(round(sh / z)))
    cx = clamp(focus_x * sx_r, crop_w * 0.5, sw - crop_w * 0.5)
    cy = clamp(focus_y * sy_r, crop_h * 0.5, sh - crop_h * 0.5)
    sub = src_surf.subsurface(
        pygame.Rect(int(round(cx - crop_w * 0.5)), int(round(cy - crop_h * 0.5)), crop_w, crop_h)
    )
    dst_surf.blit(pygame.transform.smoothscale(sub, (W, H)), (0, 0))


def draw_callout(surf, fonts, anchor_pt, elbow_pt, end_pt, title, value, color=C_CYAN, prog=1.0):
    p = clamp(prog)
    if p <= 0.05:
        return
    c = col_rgb(*color[:3])
    pygame.draw.circle(surf, c, (int(anchor_pt[0]), int(anchor_pt[1])), 6)
    pygame.draw.circle(surf, C_WHITE, (int(anchor_pt[0]), int(anchor_pt[1])), 3)
    if p < 0.5:
        k = p / 0.5
        pygame.draw.line(
            surf, c, anchor_pt,
            (int(lerp(anchor_pt[0], elbow_pt[0], k)), int(lerp(anchor_pt[1], elbow_pt[1], k))), 3
        )
        return
    pygame.draw.line(surf, c, anchor_pt, elbow_pt, 3)
    k2 = (p - 0.5) / 0.5
    cur_end = (int(lerp(elbow_pt[0], end_pt[0], k2)), int(lerp(elbow_pt[1], end_pt[1], k2)))
    pygame.draw.line(surf, c, elbow_pt, cur_end, 3)
    if k2 > 0.65:
        al = int(clamp((k2 - 0.65) / 0.35 * 228, 0, 255))
        t_s = fonts["small"].render(title, True, C_DIM)
        v_s = fonts["hud"].render(value, True, c)
        bw = max(t_s.get_width(), v_s.get_width()) + 30
        bh = 62
        bx = int(end_pt[0] if end_pt[0] >= elbow_pt[0] else end_pt[0] - bw)
        by = int(end_pt[1] - bh // 2)
        box = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(box, (14, 18, 48, al), (0, 0, bw, bh), border_radius=14)
        pygame.draw.rect(box, (*c, al), (0, 0, bw, bh), 2, border_radius=14)
        box.blit(t_s, (15, 8))
        box.blit(v_s, (15, 30))
        surf.blit(box, (bx, by))


def draw_live_gauge(surf, fonts, x, y, w, label, value_str, ratio, color=C_CYAN):
    box = pygame.Surface((w, 70), pygame.SRCALPHA)
    pygame.draw.rect(box, (14, 18, 48, 220), (0, 0, w, 70), border_radius=16)
    pygame.draw.rect(box, (*col_rgb(*color[:3]), 230), (0, 0, w, 70), 2, border_radius=16)
    box.blit(fonts["small"].render(label, True, C_DIM), (16, 10))
    v_s = fonts["hud"].render(value_str, True, color)
    box.blit(v_s, (w - v_s.get_width() - 16, 8))
    bar_w = w - 32
    pygame.draw.rect(box, (32, 42, 82), (16, 42, bar_w, 15), border_radius=8)
    pygame.draw.rect(box, color, (16, 42, max(6, int(bar_w * clamp(ratio))), 15), border_radius=8)
    surf.blit(box, (int(x), int(y)))


def draw_hud(surf, fonts, cue, total_cues, lang="en"):
    is_alert = cue.get("bot_mode") == "alert" or cue.get("sfx") in ("alarm", "impact")
    border_c = C_CORAL if is_alert else (C_GOLD if cue["speaker"] == "news" else (C_PURPLE if cue["speaker"] == "hud" else C_CYAN))

    prog = cue["id"] / float(max(1, total_cues))
    pygame.draw.rect(surf, (24, 30, 68), (0, 0, W, 6))
    pygame.draw.rect(surf, C_GOLD, (0, 0, int(W * prog), 6))

    hud = pygame.Rect(30, 22, 560, 86)
    s_hud = pygame.Surface((hud.w, hud.h), pygame.SRCALPHA)
    pygame.draw.rect(s_hud, (14, 18, 48, 212), (0, 0, hud.w, hud.h), border_radius=20)
    pygame.draw.rect(s_hud, (*border_c, 232), (0, 0, hud.w, hud.h), 3, border_radius=20)
    surf.blit(s_hud, hud.topleft)

    spk_lbl = "PARADOXSIM NEWS" if cue["speaker"] == "news" else ("PROBE-01 AI" if cue["speaker"] == "hud" else "PARADOXSIM • MINECRAFT PHYSICS")
    surf.blit(fonts["small"].render(spk_lbl, True, C_GOLD if cue["speaker"] in ("news", "hud") else C_CYAN), (52, 32))
    surf.blit(fonts["hud"].render(cue["hud_title"], True, C_CORAL if is_alert else C_WHITE), (52, 58))

    era_box = pygame.Rect(W - 470, 22, 440, 86)
    s_era = pygame.Surface((era_box.w, era_box.h), pygame.SRCALPHA)
    pygame.draw.rect(s_era, (16, 20, 52, 215), (0, 0, era_box.w, era_box.h), border_radius=20)
    pygame.draw.rect(s_era, (*C_GOLD, 235), (0, 0, era_box.w, era_box.h), 3, border_radius=20)
    surf.blit(s_era, era_box.topleft)
    surf.blit(fonts["era"].render(cue["era"], True, C_GOLD), (era_box.left + 24, era_box.top + 16))

    ly = era_box.bottom - 16
    xs, xe = era_box.left + 28, era_box.right - 28
    pygame.draw.line(surf, (62, 74, 118), (xs, ly), (xe, ly), 4)
    for idx, (p_num, _) in enumerate(PARTS_TIMELINE):
        mx = int(lerp(xs, xe, idx / max(1, len(PARTS_TIMELINE) - 1)))
        if p_num == cue["part"]:
            pygame.draw.circle(surf, C_GOLD, (mx, ly), 7)
            pygame.draw.circle(surf, C_WHITE, (mx, ly), 3)
        elif p_num < cue["part"]:
            pygame.draw.circle(surf, C_CYAN, (mx, ly), 5)
        else:
            pygame.draw.circle(surf, (86, 98, 142), (mx, ly), 4)

    sub_txt = cue["en"] if lang == "en" else cue["vi"]
    lines = wrap_lines(sub_txt, fonts["sub"], W - 320)[:2]
    box_h = 102
    sub_rect = pygame.Rect(130, H - box_h - 20, W - 260, box_h)
    s_sub = pygame.Surface((sub_rect.w, sub_rect.h), pygame.SRCALPHA)
    pygame.draw.rect(s_sub, (12, 16, 42, 214), (0, 0, sub_rect.w, sub_rect.h), border_radius=24)
    pygame.draw.rect(s_sub, (*border_c, 215), (0, 0, sub_rect.w, sub_rect.h), 2, border_radius=24)
    surf.blit(s_sub, sub_rect.topleft)

    lh = 40
    sy = sub_rect.centery - (len(lines) * lh) // 2 + 18
    for ln in lines:
        draw_centered(surf, fonts["sub"], ln, C_WHITE, W // 2, sy)
        sy += lh


async def gen_tts(speaker, text, path, lang="en", max_retries=5):
    if lang == "en":
        voice = "en-US-JennyNeural" if speaker in ("hud", "news") else "en-US-AndrewNeural"
        rate = "+4%" if speaker == "news" else "+0%"
    else:
        voice = "vi-VN-HoaiMyNeural" if speaker in ("hud", "news") else "vi-VN-NamMinhNeural"
        rate = "+4%" if speaker == "news" else "-1%"
    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            cur_rate = rate if attempt <= 3 else "+0%"
            comm = edge_tts.Communicate(text, voice, rate=cur_rate)
            await comm.save(path)
            if os.path.exists(path) and os.path.getsize(path) >= 400:
                await asyncio.sleep(0.35)
                return
        except Exception as e:
            last_err = e
            wait_s = 1.5 * attempt
            print(f"  [TTS retry {attempt}/{max_retries}] {type(e).__name__}, waiting {wait_s:.1f}s...")
            await asyncio.sleep(wait_s)
    raise RuntimeError(f"Edge-TTS failed after {max_retries} attempts: {last_err}")


def _synth_sfx(kind, rng):
    if kind == "snap":
        dur = 0.25
        t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        return np.sin(2 * np.pi * (420 + 380 * np.exp(-t * 28)) * t) * np.exp(-t * 20) * 0.24
    if kind in ("splash", "water"):
        dur = 0.75
        t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        n = np.convolve(rng.uniform(-1, 1, len(t)).astype(np.float32), np.ones(8, dtype=np.float32) / 8.0, mode="same")
        return n * np.exp(-t * 3.8) * 0.18
    if kind == "alarm":
        dur = 0.70
        t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        pulse = (np.sin(2 * np.pi * 6.0 * t) > 0).astype(np.float32)
        return np.sin(2 * np.pi * 800 * t) * pulse * np.sin(np.pi * t / dur) * 0.13
    if kind in ("impact", "jet"):
        dur = 0.80
        t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        freq = 160.0 * np.exp(-t * 4.0) + 42.0
        return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 3.2) * 0.24
    if kind in ("chime", "spark", "grow"):
        dur = 0.55
        t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        return (np.sin(2 * np.pi * 523.25 * t) + 0.6 * np.sin(2 * np.pi * 659.25 * t)) * np.exp(-t * 4.5) * 0.14
    dur = 0.18
    t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    return np.sin(2 * np.pi * 900.0 * t) * np.exp(-t * 14.0) * 0.08


def build_sfx_track(wav_path, total_dur, events):
    total_n = int(SR * (total_dur + 1.0))
    rng = np.random.default_rng(202655)
    sfx_clips = [(int(s * SR), int(s * SR) + len(c), c) for s, k in events for c in [_synth_sfx(k, rng)]]
    chunk_size = SR * 30
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        for c0 in range(0, total_n, chunk_size):
            c1 = min(total_n, c0 + chunk_size)
            t = np.arange(c0, c1, dtype=np.float32) / SR
            bed = 0.018 * np.sin(2 * np.pi * 55.0 * t) + 0.010 * np.sin(2 * np.pi * 82.5 * t + 0.4)
            for i0, i1, clip in sfx_clips:
                ov0, ov1 = max(c0, i0), min(c1, i1)
                if ov1 > ov0:
                    bed[ov0 - c0 : ov1 - c0] += clip[ov0 - i0 : ov1 - i0]
            wf.writeframes((np.clip(bed, -0.92, 0.92) * 32767).astype(np.int16).tobytes())


def fmt_srt(ms):
    ms = max(0, int(round(ms)))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def write_srt(path, entries):
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        for i, (t0, t1, txt) in enumerate(entries, 1):
            f.write(f"{i}\n{fmt_srt(t0 * 1000)} --> {fmt_srt(t1 * 1000)}\n{txt}\n\n")
