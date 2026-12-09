# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_CORAL, C_GREEN, clamp, lerp, get_backdrop, draw_centered, draw_live_gauge
from mc_assets import draw_iso_block, draw_human, draw_probe_01

CUES = [
    {"part": 3, "shot": "p3_builders_rise", "speaker": "host", "era": "5:10 • NEW CAREERS", "hud_title": "MINECRAFT BUILDERS + ENGINEERS",
     "en": "Since humans still have normal strength, heavy cranes remain essential — but veteran Minecraft Builders teamed with structural engineers suddenly become the highest-paid minds on Earth!",
     "vi": "Vì thể lực con người vẫn bình thường nên cần cẩu hạng nặng vẫn hoạt động hết công suất — nhưng các Minecraft Builder kết hợp kỹ sư xây dựng bỗng thành ngành nghề giá trị nhất hành tinh!",
     "sfx": "snap", "bot_mode": "normal"},
    {"part": 3, "shot": "p3_game_to_cad", "speaker": "hud", "era": "6:30 • FATE OF THE GAME", "hud_title": "MINECRAFT BECOMES AUTOCAD",
     "en": "Ironically, casual Minecraft player counts plummet by 90 percent — nobody wants to stack cubes after work. Instead, the game evolves into mandatory university CAD software!",
     "vi": "Nghịch lý là lượng người chơi game giải trí giảm hơn 90% vì đi làm cả ngày giữa khối vuông rồi. Tựa game chính thức lột xác thành phần mềm CAD bắt buộc tại các trường đại học!",
     "sfx": "chime", "bot_mode": "scan"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    p = clamp(cue_t / max(0.01, cue_dur))
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    if sh == "p3_builders_rise":
        surf.blit(get_backdrop("day"), (0, 0))
        pygame.draw.rect(surf, (48, 56, 86), (0, 780, W, 300))
        # Crane hoisting a 1m³ granite block
        pygame.draw.line(surf, C_GOLD, (1480, 780), (1480, 210), 16)
        pygame.draw.line(surf, C_GOLD, (1040, 230), (1600, 230), 14)
        cable_y = int(380 + math.sin(global_t * 2.0) * 35)
        pygame.draw.line(surf, C_WHITE, (1180, 230), (1180, cable_y - 45), 4)
        draw_iso_block(surf, 1180, cable_y, 54, "stone")
        draw_human(surf, 460, 780, global_t, scale=1.45, shirt=C_CYAN, hard_hat=True)
        draw_human(surf, 620, 780, global_t + 0.5, scale=1.45, shirt=C_GOLD, hard_hat=True)
        draw_centered(surf, fonts["head"], "HOLOGRAM 1M³ BLUEPRINT", C_CYAN, 540, 420)
    else:
        surf.blit(get_backdrop("lab"), (0, 0))
        draw_live_gauge(surf, fonts, 180, 250, 720, "CASUAL MINECRAFT PLAYERS", "-90% DROP", 0.10, C_CORAL)
        draw_live_gauge(surf, fonts, 180, 360, 720, "UNIVERSITY CAD ADOPTION", "100% MANDATORY", 1.0, C_GREEN)
        draw_probe_01(surf, 1380, 620, global_t, mode="scan", scale=1.55)
    return zoom, fx, fy
