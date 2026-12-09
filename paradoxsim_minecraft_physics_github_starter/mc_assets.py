# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import (
    W, H, C_CYAN, C_ICE, C_GOLD, C_AMBER, C_CORAL, C_RED, C_GREEN,
    C_LEAF, C_PURPLE, C_WHITE, C_CREAM, C_WATER, C_GRID,
    clamp, col_rgb, lerp, get_glow, draw_centered,
)

# 3-face pastel Kurzgesagt isometric block palettes: (top, left, right)
BLOCK_PALETTES = {
    "grass": ((104, 224, 126), (146, 102, 72), (112, 76, 54)),
    "dirt": ((168, 122, 88), (142, 98, 68), (108, 72, 50)),
    "stone": ((168, 178, 202), (132, 142, 168), (98, 108, 134)),
    "wood": ((188, 136, 86), (156, 106, 62), (122, 80, 46)),
    "leaf": ((92, 218, 124), (62, 184, 98), (44, 148, 78)),
    "sand": ((248, 226, 152), (224, 198, 122), (194, 168, 96)),
    "gravel": ((156, 154, 168), (124, 122, 136), (96, 94, 108)),
    "water": ((82, 206, 255), (42, 164, 242), (26, 126, 212)),
    "concrete": ((228, 234, 246), (192, 200, 218), (156, 166, 188)),
    "redstone": ((255, 92, 112), (218, 48, 74), (168, 28, 52)),
    "sponge": ((252, 226, 96), (224, 192, 62), (186, 156, 42)),
    "bedrock": ((62, 66, 88), (44, 48, 68), (28, 32, 48)),
}


def draw_iso_block(surf, cx, cy, size=48, kind="grass", outline=True):
    """Draws a crisp 3-face Kurzgesagt flat isometric 1m³ cube centered at (cx, cy)."""
    top_c, left_c, right_c = BLOCK_PALETTES.get(kind, BLOCK_PALETTES["stone"])
    hw = size * 0.866
    hh = size * 0.50

    p_top = (cx, cy - size)
    p_right = (cx + hw, cy - hh)
    p_center = (cx, cy)
    p_left = (cx - hw, cy - hh)
    p_bot_l = (cx - hw, cy + hh)
    p_bot = (cx, cy + size)
    p_bot_r = (cx + hw, cy + hh)

    pygame.draw.polygon(surf, top_c, [p_top, p_right, p_center, p_left])
    pygame.draw.polygon(surf, left_c, [p_left, p_center, p_bot, p_bot_l])
    pygame.draw.polygon(surf, right_c, [p_center, p_right, p_bot_r, p_bot])

    if kind == "grass":
        lip = size * 0.22
        pygame.draw.polygon(surf, (78, 196, 106), [p_left, p_center, (cx, cy + lip), (cx - hw, cy - hh + lip)])
        pygame.draw.polygon(surf, (58, 162, 86), [p_center, p_right, (cx + hw, cy - hh + lip), (cx, cy + lip)])

    if outline:
        ec = (22, 28, 56)
        pygame.draw.polygon(surf, ec, [p_top, p_right, p_bot_r, p_bot, p_bot_l, p_left], 2)


def draw_probe_01(surf, cx, cy, t, mode="normal", facing=1, scale=1.0, hard_hat=False, laser_to=None):
    sc = scale
    by = cy + math.sin(t * 3.2) * 8 * sc
    led = C_RED if (mode == "alert" and int(t * 8) % 2 == 0) else (C_GOLD if mode == "alert" else (C_GREEN if mode == "scan" else C_CYAN))
    surf.blit(get_glow(int(44 * sc), led, 80), (int(cx - 44 * sc), int(by + 16 * sc - 44 * sc)))

    if laser_to is not None:
        pygame.draw.line(surf, led, (int(cx + 24 * facing * sc), int(by - 48 * sc)), laser_to, 4)
        pygame.draw.circle(surf, C_WHITE, laser_to, 7)

    for side in (-1, 1):
        sh_x, sh_y = cx + int(side * 30 * sc), int(by - 36 * sc)
        hx = int(sh_x + side * 16 * sc)
        hy = int(sh_y + 22 * sc + math.sin(t * 3.2 + side) * 4 * sc)
        pygame.draw.line(surf, (164, 178, 218), (sh_x, sh_y), (hx, hy), max(4, int(7 * sc)))
        pygame.draw.circle(surf, C_GOLD, (hx, hy), max(4, int(6 * sc)))

    ew, eh = max(20, int(64 * sc)), max(26, int(84 * sc))
    pygame.draw.ellipse(surf, C_WHITE, (int(cx - ew // 2), int(by - eh), ew, eh))

    if hard_hat:
        pygame.draw.ellipse(surf, C_GOLD, (int(cx - 32 * sc), int(by - eh - 14 * sc), int(64 * sc), int(26 * sc)))
        pygame.draw.rect(surf, C_AMBER, (int(cx - 38 * sc), int(by - eh - 2 * sc), int(76 * sc), int(7 * sc)), border_radius=4)
    else:
        pygame.draw.line(surf, (172, 184, 218), (int(cx), int(by - eh + 2)), (int(cx), int(by - eh - 20 * sc)), 3)
        pygame.draw.circle(surf, led, (int(cx), int(by - eh - 20 * sc)), max(4, int(6 * sc)))

    vw, vh = max(16, int(46 * sc)), max(14, int(28 * sc))
    vx, vy = int(cx - vw // 2 + 5 * facing * sc), int(by - eh * 0.72)
    pygame.draw.rect(surf, (20, 26, 56), (vx, vy, vw, vh), border_radius=max(6, int(12 * sc)))
    blink = (t % 3.5) > 3.36
    eye_h = max(2, int(2 * sc)) if blink else max(5, int(11 * sc))
    eye_w = max(4, int(8 * sc))
    ey = vy + vh // 2 - eye_h // 2
    pygame.draw.ellipse(surf, led, (vx + int(9 * sc), ey, eye_w, eye_h))
    pygame.draw.ellipse(surf, led, (vx + vw - int(9 * sc) - eye_w, ey, eye_w, eye_h))


def draw_human(surf, cx, gy, t, scale=1.0, shirt=C_CYAN, hard_hat=False, life_vest=False, panic=0.0, talking=False):
    """Smooth curved Kurzgesagt 2D human (contrasting sharply against the blocky world)."""
    sc = scale
    p = clamp(panic)
    by = gy - (abs(math.sin(t * 8.0)) * 12 * sc * p)

    for side in (-1, 1):
        pygame.draw.line(surf, (40, 48, 86), (int(cx + side * 10 * sc), int(by - 42 * sc)), (int(cx + side * 10 * sc), int(gy)), max(5, int(9 * sc)))

    tw, th = int(38 * sc), int(48 * sc)
    ty = int(by - 86 * sc)
    pygame.draw.rect(surf, shirt, (int(cx - tw // 2), ty, tw, th), border_radius=int(14 * sc))
    if life_vest:
        pygame.draw.rect(surf, (255, 118, 38), (int(cx - tw // 2 - 2), ty + int(4 * sc), tw + 4, int(36 * sc)), border_radius=int(10 * sc))
        pygame.draw.line(surf, C_GOLD, (int(cx - tw // 2), ty + int(22 * sc)), (int(cx + tw // 2), ty + int(22 * sc)), max(3, int(4 * sc)))

    for side in (-1, 1):
        sh_x, sh_y = int(cx + side * (tw // 2)), ty + int(12 * sc)
        if p > 0.3:
            hx, hy = int(sh_x + side * 22 * sc), int(sh_y - 24 * sc + math.sin(t * 12 + side) * 6 * sc)
        else:
            hx, hy = int(sh_x + side * 12 * sc), int(sh_y + 24 * sc)
        pygame.draw.line(surf, shirt, (sh_x, sh_y), (hx, hy), max(5, int(8 * sc)))
        pygame.draw.circle(surf, (248, 206, 178), (hx, hy), max(4, int(6 * sc)))

    hr = int(22 * sc)
    hy = ty - hr + int(4 * sc)
    pygame.draw.circle(surf, (44, 38, 68), (int(cx), hy - int(4 * sc)), int(hr * 1.05))
    pygame.draw.circle(surf, (248, 206, 178), (int(cx), hy), hr)
    if hard_hat:
        pygame.draw.arc(surf, C_GOLD, (int(cx - hr * 1.1), int(hy - hr * 1.2), int(hr * 2.2), int(hr * 1.6)), 0.0, math.pi, max(6, int(10 * sc)))
        pygame.draw.line(surf, C_AMBER, (int(cx - hr * 1.25), int(hy - hr * 0.4)), (int(cx + hr * 1.25), int(hy - hr * 0.4)), max(4, int(5 * sc)))
    for side in (-1, 1):
        pygame.draw.circle(surf, (20, 24, 48), (int(cx + side * 7 * sc), hy - int(2 * sc)), max(3, int(3.5 * sc)))
    if talking:
        mh = max(3, int((3 + 4 * abs(math.sin(t * 13.0))) * sc))
        pygame.draw.ellipse(surf, (68, 32, 48), (int(cx - 6 * sc), int(hy + 8 * sc), int(12 * sc), mh))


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
        # Waist-deep translucent flood water inside the news studio!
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
