# CLAUDE.md — bộ não của dự án

Đọc file này đầu mỗi phiên. Trao đổi với người dùng bằng tiếng Việt (xưng "em", gọi "anh").

## Quy ước cập nhật

Sau mỗi thay đổi đáng kể (code, hướng dẫn, cài đặt máy, quyết định của anh), trước khi kết thúc việc:

1. Sửa các mục bên dưới cho đúng hiện trạng (sửa tại chỗ, không chồng thông tin cũ).
2. Thêm một dòng vào đầu **Nhật ký**: ngày, đã làm gì, vì sao, còn gì dở.

## Dự án là gì

Skill `roblox-shorts` cho Claude Code: làm một Short kiểu Roblox **nguyên bản, có lời kể** từ đầu đến cuối (phân tích video mẫu → viết truyện → dựng nhân vật R6 trong Blender → lồng tiếng Kokoro → animate → kiểm tra → xuất MP4). Không dùng cho code game Roblox Studio.

- Repo: `git@github.com:chinguyen901/roblox-shorts-skill.git`, nhánh `main`.
- Fork của `behindthepromptyt-a11y/roblox-shorts` (MIT). Fork thêm tự dò font và đường dẫn Blender cho Windows/Linux.
- Bản gốc chỉ chạy thử trên Mac Apple silicon.
- Không có build, test tự động hay package manifest.
- `..\shorts-studio-v7`, `..\shorts-studio-v8` là dự án khác nằm cạnh, ngoài repo này.

## Bản đồ file

| File | Vai trò |
|---|---|
| `SKILL.md` | Điểm vào của skill: quy tắc và 6 bước làm phim |
| `README.md` | Hướng dẫn cho người dùng cuối (link Releases trỏ về repo gốc) |
| `references/setup.md` | Công cụ cần cài, lệnh tải Kokoro, ghi chú Windows |
| `references/story.md` + `measurements.csv` | Công thức truyện, số đo từ 24 phim mẫu |
| `references/blender.md` | Nhân vật, bảng 30 biểu cảm, API chuyển động, camera |
| `references/audio.md` | Giọng, mix, chia khung hình |
| `references/review.md` | Kiểm tra chất lượng, so sánh trước/sau, encode, giao hàng |
| `roblox-story-kit/` | Bản nguyên của kuorwel/Roblox-shorts-kit (MIT, 2.2-local, commit `2560eb6`). Không sửa trong này |
| `references/story-kit.md` | Cách cài và dùng kit trên máy anh, những gì kit chưa có |
| `town-kit/` | Phần bổ sung của mình trên kit: phố, tóc, bóng đèn, giọng, âm thanh, render, phụ đề, ví dụ `light_bulb`, `light_bulb_full`. Anh duyệt phong cách 2026-12-28 |
| `references/town.md` | Cách làm phim bằng `town-kit/`, các lỗi đã gặp |
| `references/project-structure.md` | Cách chia thư mục và cảnh của một phim |
| `references/monetization.md` | **Luật kiếm tiền YouTube, bắt buộc cho mọi video** |
| `references/backgrounds.md`, `town-kit/setkit.py`, `town-kit/scenes.py` | Mỗi phim tự dựng bối cảnh riêng (`places.py` trong thư mục phim) bằng khối trong `setkit.py`; `scenes.py` là 15 cảnh sẵn để làm nền hoặc dự phòng |
| `setup.bat` | Cài máy mới (Windows): liệt kê thứ thiếu, hỏi một lần rồi cài; `-check` chỉ kiểm tra |
| `scripts/convert_rig.py` | `.blend` R6 không xương → GLB cho `cast.py` |
| `scripts/cast.py` | GLB hoặc `.blend` → dàn 6 nhân vật (copy `assets/source`, chạy faces, outfits, build, verify) |
| `scripts/chatterbox_lines.py` | Worker Chatterbox cho `voice.py` |
| `scripts/voice.py` | Kịch bản có mã vai → `Mix/Voice/Music/FX.wav` + `Mix.srt` |
| `scripts/plan.py` | WAV + SRT + cues → `Frames.csv`, `check.json` |
| `scripts/motion.py` | Thư viện import trong Blender: `begin, act, run, face, camkey, animateCam, life` |
| `scripts/review.py` | Quét video → `measurements.csv`, `report.json`, `Review.html` (exit 2 khi có cảnh báo) |
| `scripts/compare.py` | Video ghép BEFORE/AFTER (cần OpenCV) |
| `assets/source/faces.py`, `outfits.py` | Vẽ atlas mặt (6×5 ô) và quần áo bằng Pillow |
| `assets/source/build.py`, `deliver.py`, `poses.py` | Chạy trong Blender: UV, rig, phụ kiện, lưu `Cast.blend` |
| `assets/source/verify.py` | Kiểm tra driver biểu cảm, xương, texture đã pack |
| `assets/CREDITS.txt` | Credit model R6 |
| `dashboard/`, `start-dashboard.bat` | Xưởng phim local: `server.py`, `engine.py`, `pipelines/`, `prompts/`, `web/` |
| `references/model-routing.md` + `dashboard/models.json` | Quy tắc chọn model theo công đoạn (bắt buộc) |
| `scripts/classic_render.py`, `classic_finish.py` | Render theo phân đoạn và encode cho quy trình cũ |

## Hai quy trình

**Quy trình chính (anh chọn 2026-12-29): town**, Short YouTube 2–3 phút (mặc định ~150 giây, tối đa 180), 9:16. Quy trình cũ chỉ dùng khi anh yêu cầu.

- **Short kiểu "In this town…"** (9:16, cắt nhanh, phụ đề từng từ): dùng nguyên `roblox-story-kit/` theo `references/story-kit.md`. Anh chọn 2026-12-28. Kit có nhân vật riêng, 30 fps, có sẵn dựng cảnh và render. Hình ảnh theo `town-kit/` + `references/town.md`.
- **Quy trình cũ** (nhân vật `RobloxRig.blend`, 60 fps): các lệnh bên dưới. Không trộn hai bộ nhân vật.

## Luồng làm một phim (quy trình cũ)

```
cast.py <glb> Cast01 --solo
voice.py story.txt <model> <voices> Audio01
plan.py Audio01/Mix.wav Audio01/Mix.srt Plan01 --fps 60 --cues cues.json
(Claude tự viết script Blender cho từng cảnh, dùng motion.py)
Blender render PNG → ffmpeg encode
review.py Film.mp4 Review01 --plan Plan01/check.json --mix Audio01/Mix.wav
```

Quy trình cũ **không có** script dựng cảnh hay render: phần đó viết mới cho mỗi phim.

## Dashboard local

Mở `start-dashboard.bat` → http://127.0.0.1:8766. Ý tưởng → **duyệt kịch bản** → **duyệt ảnh từng cảnh** → render → **duyệt video**. Truyện và code cảnh do Claude Code gọi ngầm (gói Claude của anh); render, giọng, âm thanh, phụ đề chạy trên máy.

- Phim nằm ở `D:\RobloxStories\videos\<slug>` (town) và `D:\RobloxStories\classic\<slug>` (cổ điển). Trạng thái ở `dash.json`, nhật ký ở `dash.log`.
- Đường dẫn khác mặc định: `dashboard/config.local.json` (khóa xem `config()` trong `dashboard/util.py`).
- Đo trên máy anh: town Nháp ~1 giây/khung, Chuẩn ~3,4 giây/khung (1 worker). Mỗi Blender ăn ~2,3 GB RAM; thiếu RAM thì tự giảm worker.
- Blender đôi khi sập (access violation trong EEVEE, driver Intel, khi ít RAM): tự thử lại một lần.
- `render.py` của kit không được dùng; `dashboard/blender/shot_plan.py` dựng thử **mọi cảnh** để bắt lỗi trước khi tốn giờ render.
- `@S` của kit bọc mỗi cảnh trong một `lambda`: muốn lấy mã của cảnh phải mở closure.

- Công đoạn "Thiết kế bối cảnh" (sau giọng đọc, trước dựng cảnh): AI viết `places.py`, máy chụp mỗi nơi vào `places/`, AI xem ảnh và sửa một lượt. `shot_plan.py` tính cả `places.py` vào mã cảnh.
- Thêm công đoạn mới vào dây chuyền: `engine.passed_by` coi nó là đã qua với phim đã chạy xa hơn.

## Quy tắc model (bắt buộc)

Việc máy làm được thì không gọi model. Kịch bản: Opus. Code cảnh, soát ảnh, sửa: Sonnet. Tiêu đề, mô tả: Haiku. Trượt kiểm tra 2 lần thì nâng một bậc, một lần, rồi hỏi anh. Chi tiết: `references/model-routing.md`. Áp dụng cả khi làm phim bằng chat (giao subagent đúng model).

## Quy tắc bắt buộc

- Sản phẩm của phim ghi vào thư mục dự án của người dùng, không ghi vào thư mục skill. Tool luôn tạo thư mục mới (đã tồn tại thì báo lỗi).
- Không ghi đè bản anh đã sửa tay hoặc đã duyệt. "Tiếp tục" thì không làm lại phần đã xong.
- Hỏi trước khi tải hoặc cài bất cứ thứ gì; liệt kê đủ trong một lần.
- Mặc định phim mới: town, tiếng Anh, ngôi thứ nhất, 9:16, 30 fps, 2–3 phút. Có video mẫu thì theo mẫu.
- Mọi video phải theo `references/monetization.md` và qua công đoạn kiểm chính sách trước khi dựng. Chỉ dùng nhạc tự tổng hợp (Short trên 1 phút dính claim là bị chặn toàn cầu). Sổ các tập đã duyệt: `D:\RobloxStories\channel\episodes.json`.
- Claude không nghe được: nhờ anh nghe bằng tai nghe trước khi chốt.
- Trước khi anh đăng: đưa dòng credit R6 (CC BY-SA 4.0, xem README) và nhắc kiểm tra bản quyền nhạc.

## Chi tiết kỹ thuật dễ vấp

- Khung Blender đánh số từ 1: `1 + round(giây × fps)`.
- `Expression` là số nguyên 0–29, keyframe phải để CONSTANT.
- Rig R6 không có khuỷu, gối, ngón. Tên xương: `Head_01`, `Torso_00`, `Left Arm_02`, `Right Arm_03`, `Left Leg_04`, `Right Leg_05`; mesh `Object_18` (đầu), `Object_19` (thân). Chỉ đúng với đúng model GLB đó.
- `motion.py` viết cho 60 fps; `life()` chỉ gọi một lần mỗi nhân vật.
- `cast.py` chép `assets/source` vào `<out>/Source`; muốn đổi nhân vật thì sửa bản chép trong dự án.
- Tên, da, biểu cảm nằm ở `faces.py`; màu quần áo ở `outfits.py`; phụ kiện, chiều cao ở `build.py`.

## Máy của anh (kiểm tra 2026-12-28)

Windows 11. Hướng dẫn trong repo viết bằng bash: dùng Git Bash hoặc tự chuyển sang PowerShell.

| Thứ | Trạng thái |
|---|---|
| Python 3.12.10 (`py -3.12`) | Có. Lệnh `python` trên PATH trỏ bản 3.11 |
| numpy, scipy, Pillow, onnxruntime, espeakng-loader | Có (Python 3.12) |
| OpenCV | Thiếu |
| Story kit | Đã cài 2026-12-29 vào `D:\RobloxStories` (venv, Kokoro, `sherpa-onnx`, model CTC ~160 MB; không tải nhạc; chưa có file sfx ngoài bộ tự tổng hợp) |
| Blender 5.3.1 | Có (cài 2026-12-28), `C:\Program Files\Blender Foundation\Blender 5.3`, không nằm trên PATH |
| FFmpeg / ffprobe 9.1 | Có (winget Gyan.FFmpeg, trong User PATH). Shell cũ có thể chưa thấy: thêm thư mục `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin` |
| Chatterbox, Kokoro | Có sẵn ở `D:\ShortsStudio` (xem mục Giọng đọc) |

## Model đang dùng: `RobloxRig.blend`

Thay cho `roblox_r6_rigged.glb`. Bạn của anh đưa; anh xác nhận không vướng giấy phép (không cần hỏi lại).

```
py -3.12 scripts/cast.py RobloxRig.blend ../CastXX --solo
```

- `cast.py` thấy đuôi `.blend` thì gọi `scripts/convert_rig.py`: thêm 6 xương, tách đầu, xuất `Source/model.glb`, rồi dựng như cũ.
- Credit mặc định: "Base model: RobloxRig.blend, supplied by the user." (đổi bằng `--credit`). Không dùng credit Sketchfab cho model này.
- Đã chạy 2026-12-28: `verify.py` PASSED, ảnh 6 nhân vật đúng, thử đi bộ bằng `motion.py` ổn.
- Dàn đã dựng: `..\Cast01` (ngoài repo): `Cast.blend`, `Models\`, `Previews\`.
- Ảnh xem trước cả dàn: chạy `Source/build.py -- cast beauty` trong Blender với biến `ROBLOX_R6_GLB`, `ROBLOX_CREDIT`.

## Giọng đọc có sẵn (dùng chung với `shorts-studio-v8`)

Đường dẫn ghi trong `..\shorts-studio-v8\shorts-studio\voice_paths.json`.

- **Chatterbox** (MIT, offline, tiếng Anh): venv `D:\ShortsStudio\venvs\chatterbox`, cache `HF_HOME=D:\ShortsStudio\cache\hf`. Worker: `scripts/tts_chatterbox.py <job.json> <out.wav> <words.json>` của dự án đó; trả cả thời điểm từng từ.
- Thử 2026-12-28 (CPU, `HF_HUB_OFFLINE=1`): chạy được, 3 câu ngắn mất 2 phút 44 giây kể cả nạp model. Mẫu: `..\chatterbox-sample.wav`.
- Một giọng mặc định; giọng khác cần `ref_audio` (~10 giây, có quyền dùng).
- **Kokoro** ở `D:\ShortsStudio\kokoro` là bản `kokoro-onnx` (`kokoro-v1.0.onnx` + `voices-v1.0.bin`), khác định dạng mà `voice.py` của repo này đọc.
- **Đã nối vào `voice.py`** (anh duyệt giọng 2026-12-28), worker là `scripts/chatterbox_lines.py`:

```
py -3.12 scripts/voice.py story.txt ../AudioXX --chatterbox ../shorts-studio-v8/shorts-studio/voice_paths.json --roles ../Voices/roles.json
```

- `..\Voices\`: `roles.json` (N = giọng mặc định; M, D, F = đoạn mẫu `mom/dad/friend.wav` tạo bằng Kokoro `af_heart, am_michael, am_puck`), `demo-4-giong.wav`. Anh chưa nghe 3 giọng nhân vật.
- Đã chạy thử 5 câu 4 vai, `plan.py` đọc được kết quả. Đường Kokoro cũ của `voice.py` sau khi sửa **chưa chạy thử** (không có model đúng định dạng).

## Lỗi đã biết trên Windows (chưa sửa)

1. `scripts/compare.py`: mở lại `NamedTemporaryFile` khi đang mở → `PermissionError`. Đã thử lại bằng đoạn code tối giản.
2. `scripts/voice.py` (lỗi encoding): **đã sửa** 2026-12-28.
3. `scripts/review.py`: ghi `Review.html` và `report.json` không chỉ định encoding (suy từ đọc code: ký tự ngoài ASCII có thể hỏng).

Cách tạm cho 3: chạy với `PYTHONUTF8=1`.

## Nhật ký

- **2026-12-29 (4)** — Theo yêu cầu anh: bối cảnh riêng theo từng kịch bản (`setkit.py`, công đoạn `sets`). Thử thật công đoạn này trên bản sao kịch bản "My Bed Walked Out at Midnight": 7 nơi, khoảng 4 phút, 2 lượt Sonnet (~0,85 USD quy đổi API). **Chưa thử** bước dựng cảnh dùng `places.py` bằng AI. Sửa luôn lỗi phim cũ hiện "Đã dừng" vì thiếu công đoạn mới. Dashboard phải tắt mở lại mới có. Chưa commit. Sau đó theo yêu cầu anh: áp 7 bối cảnh vào `phim-moi-2` (đổi lời gọi nền trong `shots.py` bằng script, AI soát ảnh 2 vòng), đang chờ anh duyệt hình; bản cũ ở `truoc_boi_canh/`.
- **2026-12-29 (3)** — Viết `setup.bat` cho máy mới. Trên máy này mới chạy `-check`; **chưa chạy cài thật trên máy trống**. Không cài quy trình cũ (cần `shorts-studio-v8`).
- **2026-12-29 (2)** — Theo yêu cầu anh: town thành quy trình chính (2–3 phút), thêm `town-kit/scenes.py` (15 bối cảnh, đã chụp ảnh thử), luật kiếm tiền + công đoạn "Kiểm chính sách" + sổ tập. Nhắc anh: kênh đã trong YPP phải chấp nhận điều khoản mới trước 2027-01-31. Dashboard đang mở từ trước cần tắt rồi mở lại mới có code mới. Đã chạy thử một phim dài ("[THỬ]", `videos/phim-moi`) tới bước duyệt hình: 90 cảnh, 123 giây; sau đó mới chỉnh tỉ lệ 4,4 từ/giây (chưa thử lại). Chưa render phim dài, chưa thử lại quy trình cũ có bước kiểm chính sách.
- **2026-12-29** — Cài story kit, làm dashboard local cho cả hai quy trình, thêm quy tắc model. Đã chạy thật: ví dụ `light-bulb`, một phim town mới từ ý tưởng ("Where My Shadow Goes", 19 giây), xuất lại "The Red String" từ khung cũ. Nhánh `feature/dashboard`, đã gộp vào `main` 2026-12-29. Còn: anh xem/duyệt 3 video trên dashboard và nghe âm thanh; **tạo phim mới bằng quy trình cổ điển chưa chạy thử** (mới thử render/ xuất).
- **2026-12-28** — Làm xong phim đầy đủ "Light Bulb Town" (60 giây, 52 cảnh), nguồn ở `town-kit/example/light_bulb_full/`. Sửa `bulb()` trong `town.py`: đèn tắt nhanh thì tia sáng còn sót. Còn: anh nghe và duyệt phim, merge PR 1, chạy thử `town-kit/` trên Windows.
- **2026-12-28** — Làm đoạn thử 13 giây "Light Bulb Town", anh duyệt phong cách. Tách thành `town-kit/` và `references/town.md`.
- **2026-12-28** — Phân tích video mẫu Slowpoke, tìm repo miễn phí, thêm nguyên `roblox-story-kit/` theo lựa chọn của anh. Render thử trên máy đám mây (Blender 5.3.1) chạy được. Còn: cài kit trên máy anh (hỏi trước, dùng `--no-music`, workspace ở ổ D theo lời anh).
- **2026-12-28** — Nối Chatterbox vào `voice.py` (`--chatterbox`), tạo giọng mẫu cho 3 nhân vật. Chưa commit. Còn: anh nghe duyệt giọng nhân vật, OpenCV, lỗi Windows ở `compare.py` và `review.py`.
- **2026-12-28** — Tìm thấy Chatterbox, Kokoro, FFmpeg đã cài sẵn; tạo mẫu giọng Chatterbox thành công. Chờ anh nghe và quyết định có nối vào `voice.py` không.
- **2026-12-28** — Cài Blender 5.3.1, viết `convert_rig.py`, sửa `cast.py`/`build.py`/`deliver.py` để dùng `RobloxRig.blend`. Dựng và kiểm tra dàn nhân vật thành công. Chưa commit. Còn: OpenCV, giọng đọc, 3 lỗi Windows.
- **2026-12-28** — Kiểm tra `RobloxRig.blend`: thay được model GLB nếu viết script chuyển đổi (xem mục riêng). Chờ anh đồng ý cài Blender và cho biết nguồn file.
- **2026-12-28** — Đọc toàn bộ repo, tạo `CLAUDE.md`. Chưa sửa code, chưa cài gì. Còn lại: sửa 3 lỗi Windows, cài Blender/FFmpeg/OpenCV, tải model R6 và Kokoro (đều chờ anh đồng ý).
