# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_CORAL, C_RED, C_GREEN, clamp, lerp, ease_in_out, get_backdrop, draw_centered, draw_callout
from mc_assets import draw_iso_block, draw_probe_01, draw_boeing_777

CUES = [
    {"part": 2, "shot": "p2_gravity_split", "speaker": "host", "era": "2:00 • SELECTIVE GRAVITY", "hud_title": "SAND FALLS • STONE FLOATS",
     "en": "PROBE-01 splits Earth's materials in two: sand, gravel, water, and humans fall normally — while stone, dirt, wood, and concrete float effortlessly in mid-air!",
     "vi": "PROBE-01 tách đôi vật chất Trái Đất: cát, sỏi, nước và con người rơi bình thường — còn đá, đất, gỗ và bê tông đứng bất động giữa không trung không cần móng!",
     "sfx": "snap", "bot_mode": "scan"},
    {"part": 2, "shot": "p2_flying_city", "speaker": "host", "era": "3:05 • SKY METROPOLIS", "hud_title": "ZERO EARTHQUAKE DAMAGE",
     "en": "Engineers stack a dirt pillar 1,000 meters into the clouds, build an entire metropolis on top, and break the bottom block — leaving a permanent Floating City with zero fuel!",
     "vi": "Kỹ sư xếp cột đất cao 1.000 mét xuyên tầng mây, xây siêu đô thị bên trên rồi đập bỏ khối đất chân cột: cả thành phố lơ lửng vĩnh viễn mà không tốn một giọt nhiên liệu!",
     "sfx": "chime", "bot_mode": "normal"},
    {"part": 2, "shot": "p2_aviation_hazard", "speaker": "hud", "era": "4:05 • AIRSPACE CHAOS", "hud_title": "ROGUE FLOATING BLOCKS & SHADOWS",
     "en": "Yet paradise cracks fast: a Boeing 777 swerves violently around a rogue floating granite block, while towns below freeze under permanent mega-city shadows.",
     "vi": "Nhưng thiên đường sớm rạn nứt: máy bay Boeing 777 phải đánh lái gấp né khối đá vô chủ giữa hành lang bay, còn thị trấn bên dưới chìm trong bóng râm băng giá vĩnh viễn.",
     "sfx": "jet", "bot_mode": "alert"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    p = clamp(cue_t / max(0.01, cue_dur))
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    if sh == "p2_gravity_split":
        surf.blit(get_backdrop("lab"), (0, 0))
        pygame.draw.line(surf, C_CYAN, (W // 2, 140), (W // 2, 920), 4)
        draw_centered(surf, fonts["head"], "AFFECTED BY GRAVITY (SAND / GRAVEL)", C_CORAL, 480, 200)
        draw_centered(surf, fonts["head"], "GRAVITY IMMUNE (STONE / WOOD / CONCRETE)", C_GREEN, 1440, 200)
        fall_y = int(lerp(340, 780, ease_in_out((global_t * 0.55) % 1.0)))
        draw_iso_block(surf, 400, fall_y, 50, "sand")
        draw_iso_block(surf, 560, fall_y, 50, "gravel")
        draw_iso_block(surf, 1340, 480, 56, "stone")
        draw_iso_block(surf, 1520, 480, 56, "wood")
        draw_probe_01(surf, W // 2, 680, global_t, mode="scan", scale=1.2)
    elif sh == "p2_flying_city":
        surf.blit(get_backdrop("day"), (0, 0))
        # Floating mega-platform of concrete & grass blocks with skyline on top
        for i in range(-3, 4):
            draw_iso_block(surf, 960 + i * 96, 520, 54, "stone")
            draw_iso_block(surf, 960 + i * 96, 466, 54, "grass")
        for bx in (760, 960, 1160):
            draw_iso_block(surf, bx, 380, 48, "concrete")
            draw_iso_block(surf, bx, 300, 48, "concrete")
        draw_callout(surf, fonts, (960, 560), (1180, 680), (1540, 680), "EARTHQUAKE DAMAGE", "0% • NO FOUNDATION NEEDED", C_GREEN, 1.0)
    else:
        surf.blit(get_backdrop("day"), (0, 0))
        # Dark permanent shadow cast on town below
        pygame.draw.polygon(surf, (24, 34, 62), [(320, 980), (620, 320), (1300, 320), (1620, 980)])
        draw_iso_block(surf, 1180, 460, 56, "stone")
        px = int(lerp(220, 1680, p))
        py = int(460 - math.sin(p * math.pi) * 145)
        draw_boeing_777(surf, px, py, scale=1.25, tilt_deg=18 if p < 0.5 else -12)
        draw_callout(surf, fonts, (1180, 420), (1320, 260), (1660, 260), "AIRSPACE HAZARD", "ROGUE FLOATING GRANITE BLOCK", C_RED, 1.0)
    return zoom, fx, fy
