# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Âm thanh từ micro trình duyệt đi qua WebRTC (SmallWebRTC, `localhost:7860/client`) vào pipeline
Pipecat. Silero VAD và smart-turn quyết định khi nào người dùng nói xong, Deepgram chuyển giọng
nói thành chữ, LLM (qua OpenRouter) gọi tool `search_knowledge` để tra `knowledge/faq.md` rồi trả
lời, Cartesia đọc câu trả lời thành giọng nói và gửi ngược về trình duyệt. Hai observer/handler
phụ chạy song song: đo latency từng lượt và xử lý khi người dùng im lặng.

```mermaid
flowchart LR
    U(["🧑 Người dùng"]) -->|giọng nói| T1["WebRTC<br/>SmallWebRTC"]
    T1 --> VAD["Silero VAD + smart-turn<br/>VAD_STOP_SECS"]
    VAD --> STT["Deepgram STT<br/>nova-3 · vi"]
    STT --> LLM["LLM qua OpenRouter<br/>openai/gpt-4.1-mini"]
    LLM <-->|search_knowledge| KB[("📚 knowledge/faq.md")]
    LLM --> TTS["Cartesia TTS<br/>voice UUID"]
    TTS --> T2["WebRTC"] -->|giọng nói| U
    LLM -.->|user / assistant| LOG[("📝 logs/transcript-*.jsonl")]
    OBS["LatencyObserver"] -.->|latency từng lượt| LOG
    IDLE["on_user_turn_idle<br/>USER_IDLE_TIMEOUT"] -.->|nhắc / kết thúc| TTS

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class T1,T2 io
    class VAD,STT,LLM,TTS ai
    class KB,LOG,OBS,IDLE data
```

Thứ tự processor trong `src/voice_agent/bot.py`: `transport.input → STT → user aggregator (VAD,
idle) → LLM (+tool) → TTS → transport.output → assistant aggregator`.

**Domain:** "Trợ giảng Day 26": hỏi đáp về quy định và cách làm lab Day 26 (Voice Agent),
nguồn là tài liệu đề bài trong repo (`README.md`, `RULES.md`, `RUBRIC.md`, `SUBMISSION.md`,
`CHECKPOINTS.md`).
**Người dùng:** học viên K5 Track 3 đang làm lab, hỏi nhanh bằng giọng nói trong lúc làm bài.
**Phạm vi:** deadline và gia hạn, nơi nộp, đặt tên repo, làm nhóm, video demo, thang điểm và
bonus, quy định dùng AI, sao chép, xử lý lộ API key, yêu cầu knowledge base, eval, tuning,
checkpoint, `submission-check`, và các sự cố thường gặp (bị cắt lời, tự ngắt, không nghe thấy,
lỗi 401/429).
**Ngoài phạm vi:** mọi thứ không thuộc lab (giá vàng, thời tiết, học phí, nấu ăn…) → từ chối
lịch sự và gợi ý các chủ đề trên.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-3` | `STT_PROVIDER=deepgram`, `AGENT_LANGUAGE=vi` | LLM dùng key OpenRouter, mà OpenRouter không có API STT; Deepgram là provider STT thứ hai starter hỗ trợ sẵn. `nova-3` nghe tiếng Việt tốt hơn `nova-2` trong thử nghiệm #3 |
| LLM | `openai/gpt-4.1-mini` qua OpenRouter | `LLM_BASE_URL=https://openrouter.ai/api/v1`, `temperature=0.3`, `max_tokens=300` | Hỗ trợ function calling (bắt buộc để gọi `search_knowledge`), model nhỏ nên token đầu nhanh |
| TTS | Cartesia (model mặc định của Pipecat) | `TTS_PROVIDER=cartesia`, `TTS_VOICE=<UUID giọng tiếng Việt>` | OpenRouter không có API TTS; Cartesia là provider TTS thứ hai starter hỗ trợ sẵn, có giọng tiếng Việt |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=1.0`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true`, `USER_IDLE_TIMEOUT=15` | 1.0 là giá trị duy nhất đúng 5/5 và nghe trọn câu ngập ngừng; chậm hơn 0.2 khoảng 0.9 s ở p50 (mục 4) |
| Knowledge base | 21 mục, viết lại từ tài liệu đề bài lab Day 26 | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Mặc định đạt 100% (21/21) trên `eval/questions.json`; 4 câu ngoài phạm vi đều có điểm 0, nên ngưỡng 0.2 tách rõ trong/ngoài phạm vi. Điểm thấp nhất của câu trong phạm vi là 0.24 nên không tăng ngưỡng |

Ghi chú: `TTS_SPEED` và `TTS_INSTRUCTIONS` chỉ có tác dụng với TTS OpenAI; `services.py` không
truyền hai biến này sang Cartesia.

## 3. Grounding và an toàn

```mermaid
flowchart TD
    Q["Câu STT nhận dạng được"] --> C{"Chào hỏi /<br/>cảm ơn / tạm biệt?"}
    C -->|có| R1["Trả lời tự nhiên<br/>không gọi tool"]
    C -->|không| A{"Nghe rõ,<br/>đủ ý?"}
    A -->|không| R0["Hỏi lại một câu ngắn"]
    A -->|có| S["search_knowledge(query)"]
    S --> F{"found?<br/>score ≥ KB_MIN_SCORE"}
    F -->|true| R2["Trả lời ≤ 3 câu ngắn<br/>chỉ dùng results"]
    F -->|false| R3["'Xin lỗi, mình chưa có thông tin<br/>này trong tài liệu.' + gợi ý chủ đề khác"]

    classDef ok fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef no fill:#ffebee,stroke:#e53935,color:#b71c1c
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    class R1,R2,R0 ok
    class R3 no
    class C,A,F gate
```

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời bằng tiếng Việt; không
  markdown, emoji, bảng, gạch đầu dòng vì câu trả lời được đọc thành tiếng; tối đa 3 câu ngắn;
  **mọi câu hỏi kiến thức phải gọi `search_knowledge` trước** và chỉ dùng thông tin tool trả về;
  `found=false` thì nói câu từ chối cố định rồi gợi ý hỏi chủ đề khác; nghe không rõ thì hỏi lại.
- **Tool** (`src/voice_agent/tools.py`): tìm từ khoá có IDF trên heading và nội dung, bỏ dấu tiếng
  Việt (`knowledge.py`). Kết quả dưới `KB_MIN_SCORE` bị loại, nên khi `found=false` LLM không nhận
  được đoạn văn nào để "chế" câu trả lời. Query rỗng cũng trả `found=false`.
- **Giảm bịa:** `LLM_TEMPERATURE=0.3` (thấp), kiến thức chỉ nằm trong `knowledge/`, không đưa
  vào persona. Retrieval được đo offline bằng `voice-agent eval` trước khi thử bằng giọng nói.
- **Log:** `logs/transcript-*.jsonl` chỉ ghi text từng lượt, dòng `config` đầu phiên (cấu hình đã
  bỏ API key và đường dẫn tuyệt đối, `AgentConfig.public_summary`) và dòng `latency`. Không ghi
  audio, không ghi key. Thư mục `logs/` nằm trong `.gitignore`; chỉ trích đoạn đã xoá thông tin cá
  nhân vào `docs/EVALUATION.md`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

Cách đo: mỗi cấu hình chạy một phiên `voice-agent run` riêng. `LatencyObserver`
(`src/voice_agent/latency.py`) ghi mỗi lượt vào transcript hai số: `perceived_s` (từ lúc người
dùng thật sự im lặng, tức `VADUserStoppedSpeakingFrame − stop_secs`, đến
`BotStartedSpeakingFrame`) và `latency_s` (`UserStoppedSpeakingFrame → BotStartedSpeakingFrame`).
`voice-agent latency` in trung bình và p90 theo từng phiên, kèm cấu hình của phiên. Cột latency
dưới đây dùng `perceived_s`; chưa gồm trễ mạng WebRTC tới loa.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=300`, STT `nova-3` (phiên `b779fb35`) | 4.30 (p50 2.60, p90 11.21) | 0 | 2/5 | Câu đầu 11.2 s do khởi động lạnh, các câu sau 1.9–2.9 s. Sai 3 câu: 2 do STT ("hết hạn nộp" → "hết nhỏ một", "repo" → "Trời nói" nên bot hỏi lại), 1 do retrieval ("chat GPT" tách chữ, đã sửa heading sau phiên này) |
| 1 | `VAD_STOP_SECS=0.6` (phiên `13fcb0af`) | 3.54 (p50 3.00, p90 5.79) | 0 | 2/5 | Không còn khởi động lạnh 11 s như phiên 0. Câu ngập ngừng "Cho mình hỏi… Report phải đặt tên" được ghép đủ ý, nhưng bot vẫn nói chưa có thông tin. STT vẫn sai: "ChatGPT" → "gativity", "Giá vàng" → "Dạ bạn", và với câu sai này bot **tự bịa** "Hôm nay là ngày 26 trong lịch lab" mà không gọi tool. Bảy lượt vì có hai câu được hỏi lại |
| 2 | `VAD_STOP_SECS=1.0` (phiên `bd2b8ac1`) | 5.64 (p50 3.49, p90 11.02) | 0 | 5/5 | Đúng cả 5 câu dù STT vẫn sai nhẹ ("Mấy giờ" → "Bây giờ", "repo" → "Revo"): retrieval vẫn tìm đúng mục. Các câu bình thường chậm hơn phiên 1 khoảng 0.4–0.5 s (min 3.29 s so với 2.83 s), đúng bằng phần chờ VAD tăng thêm. Hai lượt rất chậm (7.0 s câu đầu, 11.0 s câu giá vàng) kéo trung bình lên |
| 3 | `STT_MODEL=nova-2` (VAD 0.2 như baseline, phiên `623b2bfd`) | 2.24 (p50 2.30, p90 2.72) | 1 | 2/5 | Nhanh nhất nhưng STT kém hơn rõ: câu 1 không ra chữ nào (bot im, 15 s sau câu nhắc im lặng bật lên), câu 2 chỉ nghe được "Cho mình hỏi", "Giá vàng" → "Giá bạn". Câu ChatGPT STT nghe đúng nhưng LLM gửi query "sử dụng ChatGPT trong lab Day 26" nên `found=false`. Bị cắt lời 1 lần ở câu ngập ngừng: bot trả lời ngay sau "Cho mình hỏi" ("Bạn muốn hỏi gì về lab Day 26?"). Latency chỉ tính 4 lượt bot trả lời người dùng; 2 lượt nhắc im lặng (15 s) bị loại |

Kết luận cấu hình chốt và trade-off: chốt **`VAD_STOP_SECS=1.0`, `STT_MODEL=nova-3`**, giữ
`LLM_MAX_TOKENS=300`, `KB_TOP_K=3`, `KB_MIN_SCORE=0.2`.

- **VAD 1.0** là cấu hình duy nhất đúng 5/5 và nghe trọn câu ngập ngừng "Ờ… cho mình hỏi… repo…"
  (ở 0.2, Deepgram cắt câu thành "Trời nói / Thì vô có đắt tên"). Cái giá là chậm hơn baseline
  khoảng 0.9 s ở trung vị (p50 3.49 s so với 2.60 s), gần đúng bằng phần chờ VAD tăng thêm. Với một
  trợ giảng hỏi đáp, trả lời đúng quan trọng hơn nhanh hơn một giây.
- **nova-2** nhanh nhất (p50 2.30 s) nhưng nghe tiếng Việt kém hơn nova-3 rõ rệt (một câu không ra
  chữ nào, một câu mất nửa sau) và là phiên duy nhất bị cắt lời, nên giữ nova-3.
- Trung bình bị kéo lên bởi vài lượt rất chậm (7–11 s) xuất hiện ở cả phiên VAD 0.2 lẫn 1.0, nên
  so sánh dựa vào p50; các lượt này đến từ phía API/mạng, không phải VAD.
- Ngoài tham số `.env`, ba phiên lộ ra hai lỗi grounding đã sửa trong code sau phiên 3:
  LLM tự trả lời không gọi tool khi STT nghe sai ("Hôm nay là ngày 26 trong lịch lab"), và LLM
  thêm "lab Day 26" vào query làm điểm retrieval tụt dưới ngưỡng. `prompts.py` giờ bắt buộc gọi tool
  với mọi câu không phải chào hỏi và cấm thêm từ vào query; mô tả tham số `query` trong
  `tools.py` nói rõ điều này. Hiệu quả được kiểm tra trong phiên đánh giá ở `docs/EVALUATION.md`.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Tool trả `found=false` → bot nói "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý chủ đề khác (prompt quy tắc 4) | Có. Offline: 4 câu `"expect": null` đạt trong `voice-agent eval`. Bằng giọng (phiên `606568f7`): 4/4 câu ngoài phạm vi bị từ chối, kể cả câu STT nghe sai "Học ví pin Uni" |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (prompt quy tắc 6); không đoán bừa | Có. "Cái đó thì sao?" → bot hỏi lại cụ thể là gì. Câu STT sai nặng thì tool `found=false` → bot nói chưa có thông tin, không bịa (phiên `606568f7` câu 1, 2) |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`: bot dừng phát ngay, nghe câu mới; transcript ghi lượt bị ngắt với `interrupted=true`. Nếu câu chen không ra chữ, Pipecat vẫn cho bot đáp lượt rỗng sau khi bị ngắt nên bot hỏi lại | Có. Bot dừng sau "Bài chấm trên 100 điểm gồm các phần:" (`interrupted=true`), hỏi lại, rồi trả lời đúng câu deadline |
| Provider lỗi 401/429/timeout | Trước khi chạy: `voice-agent check --online` gọi thử từng provider, báo key sai (401/403) hoặc hết quota (429); `validate()` chặn key thiếu. Khi đang chạy: Pipecat log lỗi, lượt đó không có tiếng trả lời, người dùng hỏi lại. Chưa có retry/fallback tự động | Một phần. `check --online` đã chạy với cấu hình hiện tại; key Deepgram cũ bị từ chối và được thay bằng key mới. Lỗi giữa phiên (401/429/timeout khi đang nói chuyện) chưa tái hiện được |
| Người dùng im lặng lâu | Sau `USER_IDLE_TIMEOUT` giây: lần đầu hỏi "Bạn còn câu hỏi nào không?", lần hai chào và kết thúc phiên; người dùng nói lại thì đếm từ đầu (`src/voice_agent/idle.py`, bài nâng cao D) | Có. Unit test `tests/test_idle.py`; bằng giọng (phiên `606568f7`): sau 15 s bot hỏi, thêm 15 s bot chào "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại bạn nhé!" và kết thúc phiên |

## 6. Reproducibility

- Python 3.14.3 (Windows, `.venv`); CI chạy Python 3.12 trên Ubuntu.
- `pipecat-ai` 1.18.0 (extras `openai, anthropic, deepgram, cartesia, runner, silero, webrtc`).
- Model: LLM `openai/gpt-4.1-mini` qua OpenRouter, STT Deepgram `nova-3`, TTS Cartesia (model
  mặc định của Pipecat 1.18), VAD Silero.
- Lệnh: `python -m pip install -e ".[dev]"`, `voice-agent check --online`, `voice-agent run`,
  `voice-agent eval`, `voice-agent latency`.
- Phần cứng / mạng khi đo latency: laptop AMD Ryzen 7 6800H, 15 GB RAM, Windows, kết nối wifi.
  STT, LLM và TTS đều chạy trên cloud (Deepgram, OpenRouter, Cartesia); máy chỉ chạy Pipecat và
  Silero VAD, nên latency phụ thuộc chủ yếu vào mạng và API hơn là CPU.
