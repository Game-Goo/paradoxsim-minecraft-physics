# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_GREEN, C_RED, C_WATER, clamp, lerp, get_backdrop, draw_centered, draw_callout
from mc_assets import draw_iso_block, draw_probe_01, draw_news_studio

CUES = [
    {"part": 4, "shot": "p4_two_buckets", "speaker": "host", "era": "7:50 • 2-BUCKET WATER", "hud_title": "INFINITE 2×2 WATER ENGINE",
     "en": "PROBE-01 digs a 2-by-2 hole and pours two iron buckets into opposite corners. Instantly, the water snaps flat and regenerates infinitely — greening the Sahara Desert!",
     "vi": "PROBE-01 đào hố 2×2 và đổ 2 xô nước vào hai góc chéo. Mặt nước lập tức phẳng lặng tái tạo vô hạn, biến sa mạc Sahara khô cằn thành cánh đồng lúa xanh mướt!",
     "sfx": "water", "bot_mode": "scan"},
    {"part": 4, "shot": "p4_news_flood", "speaker": "news", "era": "9:05 • YEAR 85 TWIST", "hud_title": "GLOBAL SEA LEVEL +12M!",
     "en": "Emergency update from Year 85! Global sea levels have surged twelve meters from billions of illegal 2-by-2 water pits! Evacuate to the Floating Cities immediately!",
     "vi": "Tin khẩn năm 85! Mực nước biển toàn cầu đã dâng thêm 12 mét do hàng tỷ hố nước 2×2 tự chế trái phép! Hãy sơ tán ngay lên các thành phố bay!",
     "sfx": "alarm", "bot_mode": "alert"},
    {"part": 4, "shot": "p4_sponge_cleanup", "speaker": "hud", "era": "9:55 • MASS CONSERVATION", "hud_title": "LAVOISIER LAW BROKEN",
     "en": "Creating water from thin air breaks Conservation of Mass and even tugs the Moon closer! Global strike teams drop dry sponges and solid blocks to erase rogue water sources.",
     "vi": "Tạo nước từ hư không phá vỡ Định luật Bảo toàn Khối lượng và kéo Mặt Trăng lại gần! Các đội phản ứng nhanh phải thả bọt biển và khối đá đặc để xóa sổ khối nước nguồn.",
     "sfx": "impact", "bot_mode": "alert"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    p = clamp(cue_t / max(0.01, cue_dur))
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    if sh == "p4_two_buckets":
        surf.blit(get_backdrop("day"), (0, 0))
        # 2x2 infinite water source surrounded by sand turning into grass
        for gx, gy in [(-1, 0), (0, -1), (1, 0), (0, 1)]:
            draw_iso_block(surf, 960 + gx * 86, 560 + gy * 48, 50, "water")
        for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            draw_iso_block(surf, 960 + ox * 86, 560 + oy * 48, 50, "grass" if p > 0.5 else "sand")
        draw_probe_01(surf, 480, 560, global_t, mode="scan", scale=1.35)
        draw_callout(surf, fonts, (960, 540), (1180, 340), (1540, 340), "2×2 SOURCE BLOCK", "INFINITE FRESH WATER 24/7", C_CYAN, 1.0)
    elif sh == "p4_news_flood":
        draw_news_studio(surf, fonts, global_t, flooded=True, lang=lang)
    else:
        surf.blit(get_backdrop("ocean"), (0, 0))
        for i in range(5):
            drop_y = int(lerp(220, 620, (p + i * 0.15) % 1.0))
            draw_iso_block(surf, 420 + i * 260, drop_y, 46, "sponge" if i % 2 == 0 else "stone")
        draw_callout(surf, fonts, (960, 620), (1140, 320), (1520, 320), "CONTAINMENT PROTOCOL", "SOLID BLOCKS ERASE WATER SOURCES", C_GOLD, 1.0)
    return zoom, fx, fy
