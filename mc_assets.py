# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import (
    W, H, C_CYAN, C_ICE, C_GOLD, C_AMBER, C_CORAL, C_RED, C_GREEN,
    C_LEAF, C_PURPLE, C_WHITE, C_CREAM, C_WATER, C_GRID,
    clamp, col_rgb, lerp, get_glow, draw_centered,
)

try:
    import skia
    HAS_SKIA = True
except ImportError:
    HAS_SKIA = False

_ASSET_CACHE = {}

BLOCK_PALETTES = {
    "grass": ((112, 232, 134), (154, 108, 76), (114, 78, 54)),
    "dirt": ((176, 128, 92), (146, 100, 70), (110, 74, 52)),
    "stone": ((178, 188, 212), (138, 148, 174), (102, 112, 138)),
    "wood": ((196, 142, 90), (162, 110, 66), (126, 82, 48)),
    "leaf": ((96, 224, 128), (64, 188, 100), (46, 152, 80)),
    "sand": ((252, 230, 158), (228, 202, 126), (196, 170, 98)),
    "gravel": ((164, 162, 176), (128, 126, 140), (98, 96, 110)),
    "water": ((92, 214, 255), (46, 170, 246), (28, 132, 218)),
    "concrete": ((236, 240, 250), (198, 206, 224), (160, 170, 192)),
    "redstone": ((255, 96, 118), (222, 52, 78), (172, 30, 56)),
    "sponge": ((254, 230, 102), (228, 196, 66), (188, 158, 44)),
    "bedrock": ((68, 72, 96), (48, 52, 74), (30, 34, 52)),
}


def _sk_color(rgb, a=255):
    return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(clamp(a, 0, 255)))


def _darken(rgb, factor=0.82):
    return col_rgb(rgb[0] * factor, rgb[1] * factor, rgb[2] * factor)


def _lighten(rgb, factor=1.14):
    return col_rgb(rgb[0] * factor, rgb[1] * factor, rgb[2] * factor)


def skia_new_surface(w, h):
    info = skia.ImageInfo.Make(int(w), int(h), skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
    return skia.Surface.MakeRaster(info)


def skia_to_pygame(sk_surf):
    img = sk_surf.makeImageSnapshot()
    raw = img.tobytes()
    return pygame.image.frombuffer(raw, (img.width(), img.height()), "RGBA").convert_alpha()


def _render_iso_block_skia(size, kind, outline):
    pad = int(size * 0.35) + 8
    w = int(math.ceil(size * 1.732)) + pad * 2
    h = int(math.ceil(size * 2.0)) + pad * 2
    cx, cy = w * 0.5, h * 0.5

    sk_surf = skia_new_surface(w, h)
    canvas = sk_surf.getCanvas()

    top_c, left_c, right_c = BLOCK_PALETTES.get(kind, BLOCK_PALETTES["stone"])
    hw, hh = size * 0.866, size * 0.50

    p_top = (cx, cy - size)
    p_right = (cx + hw, cy - hh)
    p_center = (cx, cy)
    p_left = (cx - hw, cy - hh)
    p_bot_l = (cx - hw, cy + hh)
    p_bot = (cx, cy + size)
    p_bot_r = (cx + hw, cy + hh)

    def _poly(pts):
        path = skia.Path()
        path.moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            path.lineTo(x, y)
        path.close()
        return path

    # Soft ambient drop shadow
    sh_paint = skia.Paint(
        AntiAlias=True,
        Color=_sk_color((10, 14, 34), 70),
        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(2.0, size * 0.08)),
    )
    canvas.drawPath(_poly([(p_left[0], p_bot_l[1] + 4), (p_center[0], p_bot[1] + 6), (p_right[0], p_bot_r[1] + 4), (p_center[0], cy + 4)]), sh_paint)

    # Top face with subtle pastel gradient
    top_paint = skia.Paint(
        AntiAlias=True,
        Shader=skia.GradientShader.MakeLinear(
            points=[p_top, p_center],
            colors=[_sk_color(_lighten(top_c, 1.12)), _sk_color(top_c)],
        ),
    )
    canvas.drawPath(_poly([p_top, p_right, p_center, p_left]), top_paint)

    # Left face gradient
    left_paint = skia.Paint(
        AntiAlias=True,
        Shader=skia.GradientShader.MakeLinear(
            points=[p_left, p_bot],
            colors=[_sk_color(left_c), _sk_color(_darken(left_c, 0.86))],
        ),
    )
    canvas.drawPath(_poly([p_left, p_center, p_bot, p_bot_l]), left_paint)

    # Right face gradient
    right_paint = skia.Paint(
        AntiAlias=True,
        Shader=skia.GradientShader.MakeLinear(
            points=[p_right, p_bot],
            colors=[_sk_color(right_c), _sk_color(_darken(right_c, 0.82))],
        ),
    )
    canvas.drawPath(_poly([p_center, p_right, p_bot_r, p_bot]), right_paint)

    # Grass lip
    if kind == "grass":
        lip = size * 0.24
        canvas.drawPath(
            _poly([p_left, p_center, (cx, cy + lip), (cx - hw, cy - hh + lip)]),
            skia.Paint(AntiAlias=True, Color=_sk_color((78, 202, 108))),
        )
        canvas.drawPath(
            _poly([p_center, p_right, (cx + hw, cy - hh + lip), (cx, cy + lip)]),
            skia.Paint(AntiAlias=True, Color=_sk_color((58, 168, 88))),
        )

    # Minimalist pixel-art accents on top & side faces
    if kind in ("stone", "dirt", "grass", "redstone", "sponge", "sand", "bedrock"):
        dot_c = C_GOLD if kind == "sponge" else (C_WHITE if kind == "redstone" else _darken(top_c, 0.82))
        dot_paint = skia.Paint(AntiAlias=True, Color=_sk_color(dot_c, 150))
        r_dot = max(2.2, size * 0.08)
        for ox, oy in [(-0.22, -0.52), (0.18, -0.44), (0.02, -0.26)]:
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(cx + ox * size - r_dot, cy + oy * size - r_dot * 0.6, r_dot * 2, r_dot * 1.2),
                2, 2, dot_paint
            )
        side_dot = skia.Paint(AntiAlias=True, Color=_sk_color(C_RED if kind == "redstone" else _darken(left_c, 0.75), 165))
        for ox, oy in [(-0.48, 0.06), (-0.25, 0.34), (0.34, 0.22)]:
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(cx + ox * size, cy + oy * size, r_dot * 1.5, r_dot * 1.5),
                2, 2, side_dot
            )

    # Crisp inner highlight edges
    hi_paint = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6, Color=_sk_color(C_WHITE, 90))
    canvas.drawLine(p_left[0], p_left[1], p_center[0], p_center[1], hi_paint)
    canvas.drawLine(p_center[0], p_center[1], p_right[0], p_right[1], hi_paint)

    if outline:
        out_paint = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=max(1.8, size * 0.04),
            StrokeJoin=skia.Paint.kRound_Join,
            Color=_sk_color((20, 26, 54), 220),
        )
        canvas.drawPath(_poly([p_top, p_right, p_bot_r, p_bot, p_bot_l, p_left]), out_paint)

    return skia_to_pygame(sk_surf)


def draw_iso_block(surf, cx, cy, size=48, kind="grass", outline=True):
    """Draws a smooth 3-face Kurzgesagt isometric 1m³ cube (Skia vector + cached)."""
    sz = max(12, int(round(size)))
    if HAS_SKIA:
        key = ("sk_iso", sz, kind, bool(outline))
        if key not in _ASSET_CACHE:
            _ASSET_CACHE[key] = _render_iso_block_skia(sz, kind, outline)
        img = _ASSET_CACHE[key]
        surf.blit(img, (int(cx - img.get_width() // 2), int(cy - img.get_height() // 2)))
        return

    top_c, left_c, right_c = BLOCK_PALETTES.get(kind, BLOCK_PALETTES["stone"])
    hw, hh = sz * 0.866, sz * 0.50
    p_top, p_right, p_center, p_left = (cx, cy - sz), (cx + hw, cy - hh), (cx, cy), (cx - hw, cy - hh)
    p_bot_l, p_bot, p_bot_r = (cx - hw, cy + hh), (cx, cy + sz), (cx + hw, cy + hh)
    pygame.draw.polygon(surf, top_c, [p_top, p_right, p_center, p_left])
    pygame.draw.polygon(surf, left_c, [p_left, p_center, p_bot, p_bot_l])
    pygame.draw.polygon(surf, right_c, [p_center, p_right, p_bot_r, p_bot])
    if outline:
        pygame.draw.polygon(surf, (22, 28, 56), [p_top, p_right, p_bot_r, p_bot, p_bot_l, p_left], 2)


def draw_probe_01(surf, cx, cy, t, mode="normal", facing=1, scale=1.0, hard_hat=False, laser_to=None):
    sc = scale
    by = cy + math.sin(t * 3.2) * 8 * sc
    led = C_RED if (mode == "alert" and int(t * 8) % 2 == 0) else (C_GOLD if mode == "alert" else (C_GREEN if mode == "scan" else C_CYAN))
    surf.blit(get_glow(int(48 * sc), led, 85), (int(cx - 48 * sc), int(by + 16 * sc - 48 * sc)))

    if laser_to is not None:
        pygame.draw.line(surf, led, (int(cx + 24 * facing * sc), int(by - 48 * sc)), laser_to, 4)
        pygame.draw.circle(surf, C_WHITE, laser_to, 7)

    if HAS_SKIA:
        w, h = int(160 * sc), int(180 * sc)
        sk_surf = skia_new_surface(w, h)
        c = sk_surf.getCanvas()
        mx, my = w * 0.5, h * 0.82

        # Arms
        arm_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(4.0, 7 * sc), StrokeCap=skia.Paint.kRound_Cap, Color=_sk_color((164, 178, 218)))
        hand_p = skia.Paint(AntiAlias=True, Color=_sk_color(C_GOLD))
        for side in (-1, 1):
            sx, sy = mx + side * 30 * sc, my - 36 * sc
            hx, hy = sx + side * 16 * sc, sy + 22 * sc + math.sin(t * 3.2 + side) * 4 * sc
            c.drawLine(sx, sy, hx, hy, arm_p)
            c.drawCircle(hx, hy, max(4.0, 6 * sc), hand_p)

        # Egg body with smooth 3D-like pastel gradient
        ew, eh = 64 * sc, 86 * sc
        body_rect = skia.Rect.MakeXYWH(mx - ew * 0.5, my - eh, ew, eh)
        body_p = skia.Paint(
            AntiAlias=True,
            Shader=skia.GradientShader.MakeRadial(
                center=(mx - ew * 0.18, my - eh * 0.72),
                radius=eh * 0.9,
                colors=[_sk_color(C_WHITE), _sk_color((206, 218, 242))],
            ),
        )
        c.drawOval(body_rect, body_p)

        # Hard hat or antenna
        if hard_hat:
            c.drawOval(skia.Rect.MakeXYWH(mx - 32 * sc, my - eh - 14 * sc, 64 * sc, 26 * sc), skia.Paint(AntiAlias=True, Color=_sk_color(C_GOLD)))
            c.drawRoundRect(skia.Rect.MakeXYWH(mx - 38 * sc, my - eh - 2 * sc, 76 * sc, 8 * sc), 4, 4, skia.Paint(AntiAlias=True, Color=_sk_color(C_AMBER)))
        else:
            c.drawLine(mx, my - eh + 2, mx, my - eh - 20 * sc, skia.Paint(AntiAlias=True, StrokeWidth=3, Color=_sk_color((172, 184, 218))))
            c.drawCircle(mx, my - eh - 20 * sc, max(4.0, 6 * sc), skia.Paint(AntiAlias=True, Color=_sk_color(led)))

        # Visor & glowing eyes
        vw, vh = 46 * sc, 28 * sc
        vx, vy = mx - vw * 0.5 + 5 * facing * sc, my - eh * 0.72
        c.drawRoundRect(skia.Rect.MakeXYWH(vx, vy, vw, vh), 12 * sc, 12 * sc, skia.Paint(AntiAlias=True, Color=_sk_color((20, 26, 56))))
        blink = (t % 3.5) > 3.36
        eye_h = max(2.0, 2 * sc) if blink else max(5.0, 11 * sc)
        eye_w = max(4.0, 8 * sc)
        ey = vy + vh * 0.5 - eye_h * 0.5
        eye_p = skia.Paint(AntiAlias=True, Color=_sk_color(led))
        c.drawOval(skia.Rect.MakeXYWH(vx + 9 * sc, ey, eye_w, eye_h), eye_p)
        c.drawOval(skia.Rect.MakeXYWH(vx + vw - 9 * sc - eye_w, ey, eye_w, eye_h), eye_p)

        img = skia_to_pygame(sk_surf)
        surf.blit(img, (int(cx - mx), int(by - my)))
        return

    ew, eh = max(20, int(64 * sc)), max(26, int(84 * sc))
    pygame.draw.ellipse(surf, C_WHITE, (int(cx - ew // 2), int(by - eh), ew, eh))


def draw_human(surf, cx, gy, t, scale=1.0, shirt=C_CYAN, hard_hat=False, life_vest=False, panic=0.0, talking=False):
    """Smooth curved Kurzgesagt 2D human contrasting against the blocky world."""
    sc = scale
    p = clamp(panic)
    by = gy - (abs(math.sin(t * 8.0)) * 12 * sc * p)

    if HAS_SKIA:
        w, h = int(140 * sc), int(185 * sc)
        sk_surf = skia_new_surface(w, h)
        c = sk_surf.getCanvas()
        mx, my = w * 0.5, h * 0.94

        # Ground contact shadow
        c.drawOval(skia.Rect.MakeXYWH(mx - 24 * sc, my - 5 * sc, 48 * sc, 10 * sc), skia.Paint(AntiAlias=True, Color=_sk_color((14, 18, 42), 85)))

        # Legs
        leg_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(5.0, 9 * sc), StrokeCap=skia.Paint.kRound_Cap, Color=_sk_color((42, 50, 92)))
        for side in (-1, 1):
            c.drawLine(mx + side * 10 * sc, my - 42 * sc, mx + side * 10 * sc, my - 2 * sc, leg_p)

        # Torso with gradient
        tw, th = 38 * sc, 48 * sc
        ty = my - 86 * sc
        torso_p = skia.Paint(
            AntiAlias=True,
            Shader=skia.GradientShader.MakeLinear(
                points=[(mx, ty), (mx, ty + th)],
                colors=[_sk_color(_lighten(shirt, 1.12)), _sk_color(_darken(shirt, 0.82))],
            ),
        )
        c.drawRoundRect(skia.Rect.MakeXYWH(mx - tw * 0.5, ty, tw, th), 14 * sc, 14 * sc, torso_p)

        if life_vest:
            c.drawRoundRect(skia.Rect.MakeXYWH(mx - tw * 0.5 - 2, ty + 4 * sc, tw + 4, 36 * sc), 10 * sc, 10 * sc, skia.Paint(AntiAlias=True, Color=_sk_color((255, 118, 38))))
            c.drawLine(mx - tw * 0.5, ty + 22 * sc, mx + tw * 0.5, ty + 22 * sc, skia.Paint(AntiAlias=True, StrokeWidth=max(3.0, 4 * sc), Color=_sk_color(C_GOLD)))

        # Arms
        arm_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(5.0, 8 * sc), StrokeCap=skia.Paint.kRound_Cap, Color=_sk_color(shirt))
        skin_p = skia.Paint(AntiAlias=True, Color=_sk_color((250, 210, 182)))
        for side in (-1, 1):
            sh_x, sh_y = mx + side * (tw * 0.5), ty + 12 * sc
            if p > 0.3:
                hx, hy = sh_x + side * 22 * sc, sh_y - 24 * sc + math.sin(t * 12 + side) * 6 * sc
            else:
                hx, hy = sh_x + side * 12 * sc, sh_y + 24 * sc
            c.drawLine(sh_x, sh_y, hx, hy, arm_p)
            c.drawCircle(hx, hy, max(4.0, 6 * sc), skin_p)

        # Head & hair
        hr = 22 * sc
        hy = ty - hr + 4 * sc
        c.drawCircle(mx, hy - 4 * sc, hr * 1.05, skia.Paint(AntiAlias=True, Color=_sk_color((44, 38, 68))))
        c.drawCircle(mx, hy, hr, skin_p)
        if hard_hat:
            hat_rect = skia.Rect.MakeXYWH(mx - hr * 1.12, hy - hr * 1.18, hr * 2.24, hr * 1.55)
            c.drawArc(hat_rect, 180, 180, True, skia.Paint(AntiAlias=True, Color=_sk_color(C_GOLD)))
            c.drawRoundRect(skia.Rect.MakeXYWH(mx - hr * 1.25, hy - hr * 0.45, hr * 2.5, 6 * sc), 3, 3, skia.Paint(AntiAlias=True, Color=_sk_color(C_AMBER)))

        eye_p = skia.Paint(AntiAlias=True, Color=_sk_color((20, 24, 48)))
        for side in (-1, 1):
            c.drawCircle(mx + side * 7 * sc, hy - 2 * sc, max(2.8, 3.5 * sc), eye_p)
        if talking:
            mh = max(3.0, (3 + 4 * abs(math.sin(t * 13.0))) * sc)
            c.drawOval(skia.Rect.MakeXYWH(mx - 6 * sc, hy + 8 * sc, 12 * sc, mh), skia.Paint(AntiAlias=True, Color=_sk_color((68, 32, 48))))

        img = skia_to_pygame(sk_surf)
        surf.blit(img, (int(cx - mx), int(by - my)))
        return

    pygame.draw.circle(surf, (248, 206, 178), (int(cx), int(by - 104 * sc)), int(22 * sc))


def draw_boeing_777(surf, cx, cy, scale=1.0, tilt_deg=0.0):
    sc = scale
    s = pygame.Surface((int(260 * sc), int(120 * sc)), pygame.SRCALPHA)
    mx, my = int(130 * sc), int(60 * sc)
    pygame.draw.polygon(s, C_CYAN, [(mx - 10 * sc, my), (mx - 42 * sc, my - 42 * sc), (mx + 18 * sc, my)])
    pygame.draw.ellipse(s, C_WHITE, (mx - 90 * sc, my - 18 * sc, 180 * sc, 36 * sc))
    pygame.draw.polygon(s, C_CORAL, [(mx - 82 * sc, my - 6 * sc), (mx - 104 * sc, my - 38 * sc), (mx - 62 * sc, my - 12 * sc)])
    pygame.draw.polygon(s, (192, 214, 242), [(mx - 12 * sc, my + 4 * sc), (mx - 46 * sc, my + 46 * sc), (mx + 22 * sc, my + 8 * sc)])
    rot = pygame.transform.rotozoom(s, tilt_deg, 1.0)
    surf.blit(rot, (int(cx - rot.get_width() // 2), int(cy - rot.get_height() // 2)))


def draw_news_studio(surf, fonts, t, flooded=False, lang="en"):
    surf.fill((18, 24, 58))
    top_col = C_RED if not flooded else C_AMBER
    pygame.draw.rect(surf, top_col, (0, 0, W, 86))
    if flooded:
        title = "EMERGENCY UPDATE (YEAR 85) — GLOBAL SEA LEVEL RISING +12 METERS!" if lang == "en" else "TIN KHẨN NĂM 85 — MỰC NƯỚC BIỂN DÂNG +12 MÉT!"
    else:
        title = "BREAKING NEWS — BUILDINGS & TREES TURNED INTO 1M³ CUBES!" if lang == "en" else "TIN KHẨN CẤP — THẾ GIỚI HÓA KHỐI LẬP PHƯƠNG 1M³!"
    draw_centered(surf, fonts["head"], title, C_WHITE, W // 2, 43)

    scr = pygame.Rect(140, 130, 860, 500)
    pygame.draw.rect(surf, (10, 14, 34), scr, border_radius=24)
    pygame.draw.rect(surf, top_col, scr, 4, border_radius=24)
    if flooded:
        pygame.draw.rect(surf, (186, 36, 62), (220, 210, 700, 340), border_radius=18)
        draw_centered(surf, fonts["big"], "COASTLINES SUBMERGED", C_WHITE, 570, 360)
        draw_centered(surf, fonts["hud"], "NETHERLANDS • BANGLADESH • FLORIDA UNDERWATER", C_GOLD, 570, 430)
    else:
        for i, k in enumerate(["grass", "stone", "wood", "concrete"]):
            draw_iso_block(surf, 290 + i * 185, 360 + int(math.sin(t * 2.5 + i) * 14), 48, k)
        draw_centered(surf, fonts["hud"], "LIVE: FLOATING BLOCKS ACROSS TOKYO & NEW YORK", C_CYAN, 570, 560)

    draw_human(surf, 1420, 750, t, scale=1.9, shirt=(52, 86, 164), life_vest=flooded, panic=0.35 if flooded else 0.2, talking=True)
    pygame.draw.rect(surf, (34, 46, 98), (1110, 665, 640, 210), border_radius=26)
    pygame.draw.rect(surf, C_CYAN, (1110, 665, 640, 210), 3, border_radius=26)
    draw_centered(surf, fonts["head"], "PARADOXSIM NEWS", C_GOLD, 1430, 745)

    if flooded:
        water_y = 695 + int(math.sin(t * 3.0) * 10)
        ws = pygame.Surface((W, H - water_y), pygame.SRCALPHA)
        ws.fill((42, 182, 238, 135))
        surf.blit(ws, (0, water_y))
        pygame.draw.line(surf, C_ICE, (0, water_y), (W, water_y), 5)

    pygame.draw.rect(surf, (12, 18, 48), (0, H - 185, W, 52))
    ticker = "PARADOXSIM SCIENCE SIMULATION  |  NEW EPISODES TUE • THU • SAT  |  GRAVITY ANOMALY & 1M³ BLOCK GRID ACTIVE   •   "
    tw_px = fonts["hud"].size(ticker)[0]
    off_x = int((t * 165) % max(1, tw_px))
    surf.blit(fonts["hud"].render(ticker + ticker, True, C_GOLD), (-off_x, H - 172))
