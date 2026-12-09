# -*- coding: utf-8 -*-
import math
import pygame
from mc_engine import W, H, C_CYAN, C_GOLD, C_WHITE, C_CREAM, C_CORAL, C_GREEN, clamp, lerp, ease_in_out, get_backdrop, draw_centered, draw_callout
from mc_assets import draw_iso_block, draw_human, draw_probe_01, draw_news_studio

CUES = [
    {"part": 1, "shot": "p1_bedroom_wave", "speaker": "host", "era": "0:00 • BEDROOM", "hud_title": "THE BLOCK WAVE HITS",
     "en": "On an ordinary morning, a strange luminous pulse sweeps across your bedroom — snapping your bed, desk, and walls into crisp one-meter cubes, while your body stays completely human.",
     "vi": "Một làn sóng ánh sáng kỳ lạ quét ngang phòng ngủ: chiếc giường, bàn làm việc và bức tường lập tức biến thành các khối lập phương 1m³, duy nhất cơ thể bạn vẫn mềm mại bình thường.",
     "sfx": "snap", "bot_mode": "normal"},
    {"part": 1, "shot": "p1_city_blocks", "speaker": "host", "era": "0:35 • BLOCK CITY", "hud_title": "WORLD QUANTIZED TO 1M³",
     "en": "Outside the window, entire skyscrapers, highways, and trees snap into pastel isometric cubes hovering in mid-air while bewildered pedestrians freeze below.",
     "vi": "Ngoài cửa sổ, dãy nhà cao tầng, mặt đường và hàng cây hóa thành các khối lập phương 1m × 1m lơ lửng tĩnh tại trong khi dòng người đi bộ bên dưới sững sờ đứng chôn chân.",
     "sfx": "snap", "bot_mode": "alert"},
    {"part": 1, "shot": "p1_breaking_news", "speaker": "news", "era": "0:55 • BREAKING NEWS", "hud_title": "GLOBAL GRAVITY ANOMALY",
     "en": "Breaking news on ParadoxSim! Minutes ago, concrete and wood worldwide stopped obeying gravity. Thousands of structures are floating in the sky!",
     "vi": "Bản tin khẩn cấp trên ParadoxSim! Vài phút trước, gỗ và bê tông toàn cầu đột ngột ngừng rơi. Hàng nghìn công trình đang trôi nổi trên bầu trời!",
     "sfx": "alarm", "bot_mode": "alert"},
    {"part": 1, "shot": "p1_probe_rules", "speaker": "hud", "era": "1:20 • PROBE-01 LAB", "hud_title": "5 MINECRAFT RULES • ZERO MONSTERS",
     "en": "Welcome to PROBE-01's quantum chamber. Zero zombies, zero creepers — we are overriding real Earth with five pure Minecraft physics rules while humans keep normal biology!",
     "vi": "Chào mừng đến buồng mô phỏng PROBE-01. Không quái vật, không túi đồ thần kỳ — ta chỉ ghi đè 5 quy tắc vật lý Minecraft lên Trái Đất thật với cơ thể con người bình thường!",
     "sfx": "chime", "bot_mode": "scan"},
]


def render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en"):
    p = clamp(cue_t / max(0.01, cue_dur))
    sh = cue["shot"]
    zoom, fx, fy = 1.0, W * 0.5, H * 0.5

    if sh == "p1_bedroom_wave":
        surf.blit(get_backdrop("sunset"), (0, 0))
        wave_x = int(lerp(-120, W + 120, ease_in_out(p)))
        pygame.draw.rect(surf, (44, 42, 78), (180, 180, 1560, 720), border_radius=28)
        # Bed transforms from rounded vector to isometric blocks as wave passes
        if wave_x < 780:
            pygame.draw.rect(surf, C_CORAL, (480, 620, 420, 140), border_radius=28)
            pygame.draw.rect(surf, C_CREAM, (495, 585, 110, 55), border_radius=18)
        else:
            for i in range(4):
                draw_iso_block(surf, 560 + i * 74, 680, 42, "wood")
                draw_iso_block(surf, 560 + i * 74, 636, 42, "redstone")
        draw_human(surf, 720, 650, global_t, scale=1.55, shirt=C_CYAN, panic=1.0 if wave_x > 780 else 0.0)
        pygame.draw.line(surf, C_CYAN, (wave_x, 120), (wave_x, 940), 10)
        draw_callout(surf, fonts, (wave_x, 380), (wave_x - 120, 260), (wave_x - 360, 260), "QUANTIZATION WAVE", "1M × 1M × 1M VOXEL GRID", C_CYAN, 1.0)
    elif sh == "p1_city_blocks":
        surf.blit(get_backdrop("day"), (0, 0))
        for bx in range(180, 1780, 220):
            for level in range(4):
                draw_iso_block(surf, bx, 680 - level * 88, 52, "concrete" if level > 0 else "stone")
            draw_iso_block(surf, bx + 95, 540, 40, "leaf")
        pygame.draw.rect(surf, (58, 66, 98), (0, 740, W, 340))
        for px in range(260, 1680, 190):
            draw_human(surf, px, 860, global_t + px * 0.01, scale=1.05, shirt=C_GOLD if px % 380 == 0 else C_CORAL, panic=0.6)
        zoom = lerp(1.0, 1.12, ease_in_out(p))
    elif sh == "p1_breaking_news":
        draw_news_studio(surf, fonts, global_t, flooded=False, lang=lang)
    else:
        surf.blit(get_backdrop("lab"), (0, 0))
        draw_probe_01(surf, 460, 590, global_t, mode="scan", scale=1.6, laser_to=(920, 460))
        rules = ["1. SELECTIVE BLOCK GRAVITY", "2. 2-BUCKET INFINITE WATER", "3. ETERNAL REDSTONE ENERGY", "4. 3-SEC BONE MEAL GROWTH", "5. WATER BUCKET MLG"]
        for i, r_txt in enumerate(rules):
            box = pygame.Rect(860, 230 + i * 112, 820, 84)
            pygame.draw.rect(surf, (22, 30, 72), box, border_radius=18)
            pygame.draw.rect(surf, C_CYAN if i % 2 == 0 else C_GOLD, box, 3, border_radius=18)
            draw_centered(surf, fonts["head"], r_txt, C_WHITE, box.centerx, box.centery)
    return zoom, fx, fy
