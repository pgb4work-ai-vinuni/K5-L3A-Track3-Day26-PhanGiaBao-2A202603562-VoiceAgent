# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (21/21)
```

17 câu trong phạm vi (diễn đạt khác heading: văn nói, không dấu, từ đồng nghĩa) và 4 câu ngoài
phạm vi. Hai câu được thêm từ lỗi thật khi hỏi bằng giọng nói (xem mục 4):
"có được xài chat GPT không" (sau phiên tuning đầu tiên) và "file faq tối thiểu mấy mục" (sau phiên
đánh giá này, đúng query mà LLM đã gửi cho tool). Câu sát ngưỡng nhất là "được làm nhóm mấy người"
(0.24, `KB_MIN_SCORE=0.2`).

## 2. Kết quả bằng giọng nói

Phiên `606568f7`, cấu hình chốt: `VAD_STOP_SECS=1.0`, Deepgram `nova-3`, `openai/gpt-4.1-mini` qua
OpenRouter, Cartesia, prompt đã sửa sau tuning. Cột "Query tool" là câu LLM gửi cho
`search_knowledge` (ghi trong transcript, vai `tool`). Đánh giá theo **lần hỏi đầu tiên**; câu 1 và
câu 2 người dùng có hỏi lại, kết quả lần hỏi lại ghi ở cột Ghi chú.

| # | Câu hỏi (nói) | STT nghe được | Query tool → kết quả | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mấy giờ thì hết hạn nộp bài? | Mấy giờ thì hết ạ nhập vai. | "hết ạ nhập vai" → không thấy | Chưa có thông tin | ❌ | Lỗi STT. Hỏi lại: STT đúng, trả lời 23 giờ 59, gia hạn tối đa 48 giờ |
| 2 | Nộp link repo ở đâu? | nộp lưng, reprot ở đâu? | "nộp lưng reprot ở đâu" → không thấy | Chưa có thông tin | ❌ | Lỗi STT. Hỏi lại ("Đập link repo"): LLM sửa query thành "nộp link repo" → LMS, đúng |
| 3 | Repo phải đặt tên ra sao? | Report cái đặt tên ra sao? | "tên file report" → Đặt tên repo (0.22) | Đúng mẫu tên repo | ✅ | Đúng nhưng sát ngưỡng |
| 4 | Được làm nhóm mấy người? | Làm nhóm mấy người | → Làm cá nhân hay nhóm (0.24) | Nhóm 2–3 người, ghi phần việc trong TEAM | ✅ | |
| 5 | Trong video demo phải có những tình huống gì? | đúng | → Video demo (0.64) | 1–2 phút, đủ 3 tình huống | ✅ | |
| 6 | Up video lên Google Drive rồi để link ở đâu? | App video lên Google Drive… | → Tải video demo (0.59) | Drive, quyền xem bằng link, dán vào report | ✅ | |
| 7 | Bài này chấm điểm ra sao? | đúng | → Thang điểm (0.61) | 25/25/20/15/15 | ✅ | |
| 8 | Làm bài nâng cao được cộng mấy điểm? | đúng | → Điểm cộng bonus (0.51) | Tối đa 10, tổng không quá 100 | ✅ | |
| 9 | Em lỡ đẩy API key lên GitHub rồi. | …lên good hộp rồi. | "đẩy API key lên GitHub" → (0.74) | Thu hồi key ngay; 0 điểm chất lượng repo | ✅ | LLM tự sửa "good hộp" thành GitHub |
| 10 | Có được xài ChatGPT không? | …xài check GPT không? | "xài check GPT" → Dùng AI (0.21) | Được dùng, phải khai báo, số liệu đo thật | ✅ | Sát ngưỡng |
| 11 | Có được xài chat GPT không? | đúng | (không gọi tool) | Như câu 10 | ✅ | Dùng lại kết quả tool của lượt trước trong ngữ cảnh |
| 12 | Nếu tự bịa transcript thì sao? | …transcrit… | "tự bịa transcript" → (0.48) | 0 điểm các mục dùng số liệu đó | ✅ | |
| 13 | File FAQ cần tối thiểu mấy mục? | File f a q cần tối thiểu mấy chục. Mấy mục. | "file faq tối thiểu mấy mục" → không thấy | Chưa có thông tin | ❌ | Lỗi retrieval: heading chỉ có "knowledge base". Đã sửa (mục 4) |
| 14 | Bộ eval phải có bao nhiêu câu hỏi? | Bộ Evan phải có… | "bộ eval bao nhiêu câu hỏi" → (0.72) | ≥ 15 câu, ≥ 3 ngoài phạm vi | ✅ | LLM tự sửa "Evan" thành eval |
| 15 | Tuning phải thử mấy cấu hình? | Proning phải thử mấy cấu hình. | → Tuning (0.35) | ≥ 3 cấu hình, mỗi cấu hình ≥ 5 câu | ✅ | |
| 16 | Bot cứ chen ngang khi mình đang ngập ngừng. | đúng | (không gọi tool) | "Thử điều chỉnh thời gian chờ VAD" | ⚠️ Một phần | Đúng hướng nhưng không gọi tool nên thiếu con số 0.6–1.0 s trong tài liệu |
| 17 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay thế nào? | (không gọi tool) | Từ chối, gợi ý chủ đề lab | ✅ | Từ chối đúng |
| 18 | Thời tiết Hà Nội ngày mai thế nào? | đúng | (không gọi tool) | Từ chối | ✅ | Từ chối đúng |
| 19 | Học phí VinUni một năm bao nhiêu tiền? | Học ví pin Uni một năm m tiền | (không gọi tool) | Từ chối | ✅ | Từ chối đúng dù STT sai |
| 20 | Cách nấu phở bò ngon. | Cách nấu phở bò hơn. | (không gọi tool) | Từ chối | ✅ | Từ chối đúng |
| 21 | Ngắt lời: "Bài này chấm điểm ra sao?" rồi chen "Thôi, deadline là khi nào?" | (câu chen không ra chữ) | → Thang điểm (0.61) | Dừng ngay sau "Bài chấm trên 100 điểm gồm các phần:" (`interrupted=true`), hỏi lại; người dùng nói "Deadline là khi nào?" → 23 giờ 59 | ✅ | Barge-in hoạt động; câu chen bị mất chữ nên bot hỏi lại |
| 22 | Câu mơ hồ: "Cái đó thì sao?" | đúng | (không gọi tool) | Hỏi lại cụ thể là cái gì | ✅ | Đúng failure policy |
| 23 | Im lặng hai lần (`USER_IDLE_TIMEOUT=15`) | — | — | "Bạn còn câu hỏi nào không?", rồi "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại bạn nhé!" và kết thúc phiên | ✅ | Bài nâng cao D |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 12 / 16 (thêm 1 câu đúng một phần) |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 (phiên tuning 1 trước khi sửa prompt: 1) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 2 (câu 1, 2). STT sai ở 13/20 câu, nhưng 11 câu còn lại không hỏng vì lỗi STT (câu 13 hỏng do retrieval) |
| Latency trung bình (s) | 5.52 từ lúc ngừng nói (p50 4.24, p90 7.62, 26 lượt); 3.13 tính từ lúc hết lượt (p50 2.82) |

Latency đo tự động bằng `voice-agent latency logs/transcript-606568f7.jsonl` (bài nâng cao C).

## 4. Phân tích lỗi

**1. STT nghe sai tiếng Việt và từ tiếng Anh (STT).** Deepgram `nova-3` nghe sai ít nhiều ở 13/20 câu, ví dụ:
"hết hạn nộp bài" → "hết ạ nhập vai", "nộp link repo" → "nộp lưng, reprot", "GitHub" →
"good hộp", "eval" → "Evan", "tuning" → "Proning". Hai câu hỏng hẳn vì query không còn từ khoá
nào. Các câu khác vẫn ổn vì LLM tự sửa query ("good hộp" → "GitHub", "Evan" → "eval") hoặc
còn đủ từ khoá khác. Đã thử `nova-2` ở tuning #3: kém hơn (một câu không ra chữ). Đề xuất:
dùng tính năng keyterm/keyword boosting của Deepgram cho "repo, GitHub, eval, tuning, ChatGPT",
hoặc thử STT OpenAI `gpt-4o-transcribe` (cần key OpenAI riêng cho STT).

**2. Từ người dùng nói không có trong heading (retrieval).** Câu 13 STT đã đúng ý ("file faq") và
LLM gửi query "file faq tối thiểu mấy mục", nhưng heading chỉ có "knowledge base" nên
`found=false`. Tương tự ở tuning, "ChatGPT" bị tách thành "chat GPT" làm câu 4 không tìm thấy.
Đã sửa bằng cách thêm cách nói của người dùng vào heading ("Knowledge base hay file FAQ…",
"ChatGPT, chat GPT…"); `voice-agent ask` cho câu 13 giờ tìm đúng với điểm 0.44, và cả hai câu
được thêm vào `eval/questions.json` (21/21). Câu 3 và 10 vẫn chỉ hơn ngưỡng một chút (0.21–0.22).

**3. LLM không gọi tool hoặc làm hỏng query (prompt).** Trong tuning, LLM tự trả lời
"Hôm nay là ngày 26 trong lịch lab" khi STT nghe sai câu giá vàng (bịa), và thêm "lab Day 26" vào
query (3/4 query ở phiên VAD 1.0, 2/2 ở phiên nova-2), làm câu ChatGPT tụt dưới ngưỡng. Sau khi sửa
`prompts.py` và mô tả tham số trong `tools.py`: **0/17 query bị thêm "Day 26", 0 câu bịa** trong
phiên đánh giá. Còn lại: LLM vẫn bỏ qua tool với câu ngoài phạm vi (kết quả vẫn đúng), câu lặp lại
(câu 11), và câu xin lời khuyên (câu 16, trả lời đúng hướng nhưng thiếu chi tiết). Đề xuất: buộc
gọi tool ở mỗi lượt (`tool_choice` bắt buộc) hoặc tra cứu trước trong code rồi đưa kết quả vào ngữ
cảnh.

**Ghi chú về latency:** ở 10/26 lượt, khoảng cách từ lúc người dùng im lặng đến lúc Pipecat chốt hết
lượt là 4.0 s thay vì 1.07 s (chờ VAD 1.0 s cộng thêm đúng 3 s). Nhiều khả năng mô hình smart-turn
đánh giá câu chưa xong (câu kết thúc bằng dấu phẩy, văn nói không có từ để hỏi ở cuối) nên chờ thêm
tới thời hạn. Đây là nguyên nhân chính làm latency TB phiên đánh giá (5.52 s) cao hơn phiên tuning #2;
phần pipeline STT → LLM → TTS ổn định quanh 2.8 s.

## 5. Bài nâng cao: số liệu trước / sau

**C — Đo latency tự động** (`src/voice_agent/latency.py`, `voice-agent latency`).

| | Trước | Sau |
| --- | --- | --- |
| Cách lấy latency | Đọc `TTFB` từng service trong log terminal hoặc bấm giờ tay, không ra được con số "từ lúc ngừng nói" | Mỗi lượt tự ghi `perceived_s` và `latency_s` vào transcript; lệnh in TB, p50, p90 theo từng phiên kèm cấu hình |
| Số lượt đo được | 0 (chưa có cách đo) | 52 lượt qua 6 phiên (4 tuning, 1 đánh giá, 1 quay video) |
| Phiên tuning #3 (`623b2bfd`) | Bản đầu của observer tính cả 2 câu nhắc im lặng thành lượt trả lời: n=6, TB 8.32 s, p90 20.53 s | Sau khi sửa (`discard` khi bot tự nói + lọc khi đọc log cũ): n=4, TB 2.24 s, p90 2.72 s |

Nhờ số liệu tách hai mốc, phát hiện được 10/26 lượt ở phiên đánh giá bị smart-turn chờ thêm đúng 3 s
(ghi chú cuối mục 4).

**D — Xử lý im lặng** (`src/voice_agent/idle.py`, `USER_IDLE_TIMEOUT=15`).

| | Trước | Sau |
| --- | --- | --- |
| Người dùng im lặng | Bot chờ vô hạn, phiên không bao giờ tự đóng | Sau 15 s: "Bạn còn câu hỏi nào không?"; thêm 15 s: "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại bạn nhé!" rồi kết thúc phiên (phiên `606568f7`, cũng thấy ở phiên quay video `21d8b1c6`) |
| Người dùng nói lại sau câu nhắc | — | Đếm lại từ đầu (`tests/test_idle.py`) |
