# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_RED, C_GREEN, clamp, get_backdrop, draw_centered, draw_live_gauge
from mc_assets import draw_iso_block, draw_probe_01

CUES = [
    {"part": 6, "shot": "p6_earth_year500", "speaker": "host", "era": "14:00 • YEAR 500", "hud_title": "HONEYCOMB MINES & SKY RAILS",
     "en": "Five hundred years later, Earth is unrecognizable: millions of 1-by-2 tunnels honeycomb the crust down to bedrock, while sky islands connect via glowing Redstone rails.",
     "vi": "Sau 500 năm, lòng đất Trái Đất chằng chịt hàng trăm triệu đường hầm 1×2 như tổ ong tới tận đá nền, còn hàng chục nghìn thành phố bay nối nhau bằng đường ray Đá Đỏ rực sáng.",
     "sfx": "chime", "bot_mode": "scan"},
    {"part": 6, "shot": "p6_verdict_outro", "speaker": "host", "era": "15:15 • FINAL VERDICT", "hud_title": "SURVIVAL: 9.5/10 • WATCH THE BUCKETS!",
     "en": "Humanity achieves 9.5 out of 10 prosperity — yet our greatest existential threat is a single kid with two water buckets! Would you become a Sky Architect or Redstone Engineer? Comment below!",
     "vi": "Văn minh đạt độ thịnh vượng 9,5/10 — nhưng mối đe dọa diệt vong lớn nhất lại là một đứa trẻ cầm hai xô nước! Bạn sẽ chọn làm Kỹ sư Thành phố Bay hay Nhà máy Đá Đỏ? Bình luận ngay nhé!",
     "sfx": "chime", "bot_mode": "normal"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    if sh == "p6_earth_year500":
        surf.blit(get_backdrop("night"), (0, 0))
        # Underground honeycomb 1x2 tunnels down to bedrock
        for row in range(3):
            for col_i in range(9):
                bx = 220 + col_i * 185
                by = 620 + row * 95
                if (row + col_i) % 3 != 0:
                    draw_iso_block(surf, bx, by, 44, "bedrock" if row == 2 else "stone")
        # Floating islands connected by glowing Redstone rails
        pygame.draw.line(surf, C_RED, (420, 320), (1500, 320), 6)
        for ix in (420, 960, 1500):
            draw_iso_block(surf, ix, 360, 52, "grass")
            draw_iso_block(surf, ix, 295, 42, "concrete")
        draw_centered(surf, fonts["big"], "EARTH — YEAR 500 OF BLOCK PHYSICS", C_GOLD, W // 2, 180)
    else:
        surf.blit(get_backdrop("lab"), (0, 0))
        draw_probe_01(surf, 420, 600, global_t, mode="normal", scale=1.6)
        draw_live_gauge(surf, fonts, 780, 230, 880, "CLIMATE & FOOD SECURITY (CO2 = 280 PPM)", "10 / 10", 1.0, C_GREEN)
        draw_live_gauge(surf, fonts, 780, 330, 880, "ENERGY & SKY CONSTRUCTION", "10 / 10", 1.0, C_CYAN)
        draw_live_gauge(surf, fonts, 780, 430, 880, "TRADITIONAL ECONOMY STABILITY", "1 / 10", 0.1, C_RED)
        draw_live_gauge(surf, fonts, 780, 530, 880, "OVERALL HUMAN PROSPERITY", "9.5 / 10", 0.95, C_GOLD)
        draw_centered(surf, fonts["head"], "SUBSCRIBE TO PARADOXSIM • TUE / THU / SAT", C_WHITE, 1220, 690)
    return zoom, fx, fy
