# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (20/20)
```

16 câu trong phạm vi (diễn đạt khác heading: văn nói, không dấu, từ đồng nghĩa) và 4 câu ngoài
phạm vi. Câu "có được xài chat GPT không" được thêm sau phiên giọng nói đầu tiên, khi Deepgram tách
"ChatGPT" thành "chat GPT" làm retrieval trả `found=false` (xem mục 4). Câu khó nhất: "file faq cần tối thiểu mấy mục" (điểm 0.21, sát ngưỡng `KB_MIN_SCORE=0.2`,
vì người dùng nói "file faq" còn heading dùng "knowledge base") và "được làm nhóm mấy người" (0.24).

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

TODO: 3 lỗi đáng chú ý nhất, nguyên nhân (STT / retrieval / prompt / TTS) và cách đã sửa
hoặc đề xuất sửa.
