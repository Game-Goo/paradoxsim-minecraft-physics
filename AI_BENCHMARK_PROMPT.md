# Prompt Chuẩn Để Gửi Lần Lượt Cho 2 AI (So Sánh Công Bằng)

Copy đoạn prompt dưới đây kèm theo file `mc_engine.py`, `mc_assets.py` và file `partX.py` (từ `part1.py` đến `part6.py`) rồi gửi cho từng bên để mở rộng từng phần lên chuẩn 2,5–3 phút (~15–20 shots/phần, tổng cả 6 phần ~15–17 phút, ~6.000–8.000 dòng code):

---

**PROMPT:**
> Bạn hãy nâng cấp và viết đầy đủ file `partX.py` cho dự án mô phỏng khoa học 2D phong cách Kurzgesagt (`ParadoxSim — What If Real Earth Followed Minecraft Physics?`).
>
> **Yêu cầu bắt buộc:**
> 1. Giữ nguyên cấu trúc hàm `render(surf, cue, cue_t, cue_dur, global_t, fonts, lang="en")` và danh sách `CUES` tương thích 100% với `mc_engine.py`, `mc_assets.py` và `render_all.py`.
> 2. Mở rộng phần này lên **16–20 phân cảnh (shots) độc lập**, thời lượng đọc liền mạch **2,5 – 3 phút** (mỗi câu ~8–10 giây, có cả `"en"` và `"vi"`).
> 3. **KHÔNG lặp lại góc quay hay bố cục tĩnh:** mỗi shot phải có chuyển động vật thể hợp lý (con người cong mềm mại tương tác với thế giới khối vuông 1m³, phương tiện, hệ hạt, đồng hồ số liệu động, đường chỉ dẫn `draw_callout`).
> 4. **TUYỆT ĐỐI KHÔNG dùng rung màn hình (Zero Screen Shake)** — chỉ dùng chuyển động vật thể và dolly zoom mượt.
> 5. Bảng màu **tươi sáng, tương phản cao** (pastel + neon nhấn sáng).
> 6. Code sạch, không lỗi biên dịch, mọi giá trị RGB/alpha phải kẹp an toàn trong `[0, 255]`.
