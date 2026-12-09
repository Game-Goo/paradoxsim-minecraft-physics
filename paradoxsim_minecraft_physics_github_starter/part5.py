# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_RED, C_GREEN, C_WATER, clamp, lerp, get_backdrop, draw_centered
from mc_assets import draw_iso_block, draw_human

CUES = [
    {"part": 5, "shot": "p5_three_pillars", "speaker": "host", "era": "11:00 • POST-SCARCITY", "hud_title": "REDSTONE • BONE MEAL • MLG WATER",
     "en": "Three breakthroughs launch a post-scarcity era: Redstone torches power pistons eternally with zero heat loss, Bone Meal grows giant oaks in three seconds dropping CO2 to 280 ppm...",
     "vi": "Ba đột phá mở ra kỷ nguyên hậu khan hiếm: đuốc Đá Đỏ chạy piston vĩnh cửu không hao nhiệt, Bột Xương biến mầm thành cây cổ thụ trong 3 giây đưa CO2 về 280 ppm...",
     "sfx": "grow", "bot_mode": "scan"},
    {"part": 5, "shot": "p5_mlg_bucket", "speaker": "host", "era": "12:25 • WATER BUCKET MLG", "hud_title": "100% KINETIC ENERGY CANCELED",
     "en": "And an engineer falling at 200 km/h from a floating city pours a single water bucket 0.1 seconds before impact — canceling 100 percent of kinetic energy without a scratch!",
     "vi": "Và một kỹ sư rơi từ thành phố bay ở tốc độ 200 km/h chỉ cần đổ 1 xô nước trước va chạm 0,1 giây — triệt tiêu 100% động năng rơi tự do mà không hề trầy xước!",
     "sfx": "splash", "bot_mode": "normal"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    p = clamp(cue_t / max(0.01, cue_dur))
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    surf.blit(get_backdrop("lab"), (0, 0))
    # 3-panel simultaneous showcase
    titles = [("REDSTONE (∞ POWER)", C_RED), ("BONE MEAL (3s TREE)", C_GREEN), ("WATER BUCKET MLG", C_CYAN)]
    for idx, (t_lbl, col) in enumerate(titles):
        rx = 70 + idx * 605
        rect = pygame.Rect(rx, 165, 570, 710)
        pygame.draw.rect(surf, (18, 26, 62), rect, border_radius=24)
        pygame.draw.rect(surf, col, rect, 3, border_radius=24)
        draw_centered(surf, fonts["head"], t_lbl, col, rect.centerx, 215)

    # Panel 1: Redstone piston oscillating smoothly
    piston_dx = int(math.sin(global_t * 6.0) * 32)
    draw_iso_block(surf, 250, 560, 44, "redstone")
    draw_iso_block(surf, 410 + piston_dx, 560, 44, "stone")

    # Panel 2: Bone meal tree growing rapidly
    grow = clamp(p * 1.4)
    draw_iso_block(surf, 960, 720, 46, "grass")
    trunk_h = int(lerp(24, 210, grow))
    pygame.draw.rect(surf, (156, 106, 62), (942, 680 - trunk_h, 36, trunk_h))
    if grow > 0.35:
        for ox, oy in [(-55, -20), (55, -20), (0, -68), (0, 12)]:
            draw_iso_block(surf, 960 + ox, 660 - trunk_h + oy, 38, "leaf")

    # Panel 3: Engineer falling and landing safely in 1m water block
    fall_p = (global_t * 0.55) % 1.0
    ey = int(lerp(310, 690, fall_p))
    draw_iso_block(surf, 1565, 735, 48, "water")
    draw_human(surf, 1565, ey, global_t, scale=1.15, shirt=C_GOLD, hard_hat=True)
    if sh == "p5_mlg_bucket":
        zoom, fx, fy = 1.26, 1565.0, 540.0
    return zoom, fx, fy
