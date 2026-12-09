# -*- coding: utf-8 -*-
"""
PARADOXSIM — MINECRAFT PHYSICS ON REAL EARTH (MODULAR GITHUB EDITION)
Run:
  py render_all.py --preview --lang en --fps 30
  py render_all.py --part 1 --lang en --fps 30
  py render_all.py --merge --lang en --fps 30
  py render_all.py --lang en --fps 60
"""
import argparse
import asyncio
import os
import numpy as np
import pygame

try:
    from moviepy import AudioFileClip, CompositeAudioClip, VideoClip, VideoFileClip, concatenate_videoclips
    MOVIEPY_V2 = True
except ImportError:
    from moviepy.editor import AudioFileClip, CompositeAudioClip, VideoClip, VideoFileClip, concatenate_videoclips
    MOVIEPY_V2 = False

import mc_engine as eng
import part1, part2, part3, part4, part5, part6

PART_MODULES = {1: part1, 2: part2, 3: part3, 4: part4, 5: part5, 6: part6}
AUDIO_DIR = "mc_audio_cache"
PARTS_DIR = "mc_rendered_parts"


def collect_cues(part_num=0, preview=False):
    all_cues = []
    for p in range(1, 7):
        if part_num and p != part_num:
            continue
        mod = PART_MODULES[p]
        cues = mod.CUES[:1] if preview else mod.CUES
        for c in cues:
            item = dict(c)
            item["module"] = mod
            all_cues.append(item)
    for idx, c in enumerate(all_cues, 1):
        c["id"] = idx
    return all_cues


def main():
    parser = argparse.ArgumentParser(description="ParadoxSim Modular Renderer: Minecraft Physics on Real Earth")
    parser.add_argument("--preview", action="store_true", help="Render 1 showcase shot per part (~45s)")
    parser.add_argument("--part", type=int, choices=[0, 1, 2, 3, 4, 5, 6], default=0, help="Render specific part (1..6)")
    parser.add_argument("--merge", action="store_true", help="Merge rendered parts 1..6 into final MP4")
    parser.add_argument("--fps", type=int, default=30, help="FPS (30 or 60)")
    parser.add_argument("--lang", choices=["en", "vi"], default="en", help="Language (en or vi)")
    parser.add_argument("--aa", type=float, default=1.5, help="Supersampling AA (1.5 crisp, 1.0 fast)")
    parser.add_argument("--no-tts", action="store_true", help="Skip Edge-TTS and use word-count fallback durations")
    args = parser.parse_args()

    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(PARTS_DIR, exist_ok=True)

    if args.merge:
        files = [os.path.join(PARTS_DIR, f"mc_{args.lang}_p{i}.mp4") for i in range(1, 7)]
        missing = [f for f in files if not os.path.exists(f)]
        if missing:
            print("Missing part files:", missing)
            return
        clips = [VideoFileClip(f) for f in files]
        final = concatenate_videoclips(clips, method="compose")
        out = f"paradoxsim_minecraft_physics_{args.lang}_{args.fps}fps.mp4"
        final.write_videofile(out, fps=args.fps, codec="libx264", audio_codec="aac", bitrate=eng.BITRATE, threads=4)
        print("MERGED:", out)
        return

    pygame.init()
    stage_surf = pygame.Surface((eng.W, eng.H))
    aa_scale = eng.clamp(args.aa, 1.0, 2.0)
    aa_surf = pygame.Surface((int(eng.W * aa_scale), int(eng.H * aa_scale))) if aa_scale > 1.05 else None
    out_surf = pygame.Surface((eng.W, eng.H))
    fonts = eng.init_fonts()

    selected = collect_cues(part_num=args.part, preview=args.preview)
    if args.preview:
        out_mp4, tag = f"paradoxsim_minecraft_preview_{args.lang}_{args.fps}fps.mp4", "prev"
    elif args.part:
        out_mp4, tag = os.path.join(PARTS_DIR, f"mc_{args.lang}_p{args.part}.mp4"), f"p{args.part}"
    else:
        out_mp4, tag = f"paradoxsim_minecraft_physics_{args.lang}_{args.fps}fps.mp4", "full"

    print(f"=== PARADOXSIM MINECRAFT PHYSICS | {len(selected)} SHOTS | {args.fps} FPS | LANG={args.lang.upper()} ===")

    timeline, audio_clips, sfx_events, srt_entries = [], [], [], []
    cur_t = 0.0
    for cue in selected:
        spoken = cue["en"] if args.lang == "en" else cue["vi"]
        mp3 = os.path.join(AUDIO_DIR, f"mc_{args.lang}_p{cue['part']}_{cue['shot']}_{cue['id']:03d}.mp3")
        if (not args.no_tts) and eng.HAS_EDGE_TTS:
            if not os.path.exists(mp3) or os.path.getsize(mp3) < 400:
                print(f"  [TTS {cue['id']:03d}/{len(selected)}] P.{cue['part']} | {cue['shot']}")
                asyncio.run(eng.gen_tts(cue["speaker"], spoken, mp3, lang=args.lang))
            ac = AudioFileClip(mp3)
            dur_c = ac.duration + 0.22
            audio_clips.append((cur_t, ac))
        else:
            dur_c = max(5.0, len(spoken.split()) * 0.38)
        srt_entries.append((cur_t, cur_t + dur_c - 0.12, spoken))
        sfx_events.append((cur_t, cue.get("sfx", "chime")))
        timeline.append((cur_t, cur_t + dur_c, cue))
        cur_t += dur_c

    total_dur = cur_t

    def _make_frame(t):
        active = timeline[-1]
        for item in timeline:
            if item[0] <= t < item[1]:
                active = item
                break
        t0, t1, c_obj = active
        cue_t, cue_dur = max(0.0, t - t0), max(0.01, t1 - t0)
        z, fx, fy = c_obj["module"].render(stage_surf, c_obj, cue_t, cue_dur, t, fonts, lang=args.lang)
        if aa_surf is not None:
            pygame.transform.smoothscale(stage_surf, aa_surf.get_size(), aa_surf)
            eng.apply_smooth_camera(aa_surf, out_surf, z, fx, fy)
        else:
            eng.apply_smooth_camera(stage_surf, out_surf, z, fx, fy)
        eng.draw_hud(out_surf, fonts, c_obj, total_cues=len(selected), lang=args.lang)
        return np.transpose(pygame.surfarray.array3d(out_surf), (1, 0, 2))

    main_vid = VideoClip(_make_frame, duration=total_dur)
    sfx_wav = os.path.join(AUDIO_DIR, f"sfx_mc_{args.lang}_{tag}.wav")
    eng.build_sfx_track(sfx_wav, total_dur, sfx_events)
    sfx_clip = AudioFileClip(sfx_wav)
    sfx_clip = sfx_clip.subclipped(0, total_dur) if MOVIEPY_V2 else sfx_clip.subclip(0, total_dur)
    if audio_clips:
        placed = [a.with_start(st_a) if MOVIEPY_V2 else a.set_start(st_a) for st_a, a in audio_clips]
        tot_a = CompositeAudioClip(placed + [sfx_clip])
    else:
        tot_a = sfx_clip
    main_vid = main_vid.with_audio(tot_a) if MOVIEPY_V2 else main_vid.set_audio(tot_a)

    eng.write_srt(f"sub_minecraft_{args.lang}_{tag}.srt", srt_entries)
    main_vid.write_videofile(out_mp4, fps=args.fps, codec="libx264", audio_codec="aac", bitrate=eng.BITRATE, threads=4, preset="medium")
    print("DONE:", out_mp4)


if __name__ == "__main__":
    main()
