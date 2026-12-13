# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Phan Gia Bao — 2A202603562
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Trợ giảng Day 26 — hỏi đáp về quy định và cách làm lab Day 26 (Voice Agent)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1Gv3cJT0OHlR0DnEeqAkL9x2Nca8QoM9Q/view?usp=sharing

## Bài nâng cao đã làm

- **C — Đo latency tự động:** `src/voice_agent/latency.py` (observer Pipecat ghi latency từng lượt
  vào transcript), lệnh `voice-agent latency` in trung bình và p90; test `tests/test_latency.py`.
- **D — Xử lý im lặng:** `src/voice_agent/idle.py` + handler `on_user_turn_idle` trong `bot.py`,
  biến `.env` `USER_IDLE_TIMEOUT`; test `tests/test_idle.py`.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude (Anthropic) | Đọc hướng dẫn và lập kế hoạch; hướng dẫn cấu hình `.env` với OpenRouter + Deepgram + Cartesia; viết code và test bài nâng cao C (`latency.py`, lệnh `voice-agent latency`) và D (`idle.py`, `USER_IDLE_TIMEOUT`); soạn các phần mô tả trong `ARCHITECTURE.md`; soạn `knowledge/faq.md` (từ tài liệu đề bài) và `eval/questions.json`; đọc transcript tôi đo để điền bảng tuning, `docs/EVALUATION.md` và phân tích lỗi; sửa prompt/tool sau khi phát hiện lỗi grounding; ghi query của tool vào transcript |

Số liệu latency, transcript và kết quả đánh giá bằng giọng nói do tôi tự đo khi chạy thật.
