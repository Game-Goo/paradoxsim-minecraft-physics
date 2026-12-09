# ParadoxSim — What If Real Earth Followed Minecraft Physics? (15–17 Min)

Modular Python (`pygame-ce` + `edge-tts` + `moviepy`) animation repository designed for clean multi-part development (6,000–8,000+ lines total without repeating shots).

## Structure
- `mc_engine.py`: Core engine (1920x1080, 1.5x AA, smooth zero-shake camera, HUD, Edge-TTS 5x retry, SFX).
- `mc_assets.py`: Reusable Kurzgesagt 2D assets (Isometric 3-face blocks, curved humans, PROBE-01, Boeing 777, News Studio).
- `part1.py` .. `part6.py`: Independent scene modules for each part of the 6-part script.
- `render_all.py`: Unified CLI renderer (`--preview`, `--part 1..6`, `--merge`, `--lang en/vi`, `--fps 30/60`).
- `.github/workflows/render_parts.yml`: Parallel GitHub Actions workflow to render all 6 parts on the cloud.
- `AI_BENCHMARK_PROMPT.md`: Identical expansion prompt you can send to both Claude and Gemini to compare quality fairly.

## Quick Run
```powershell
pip install -r requirements.txt
py render_all.py --preview --lang en --fps 30
```
