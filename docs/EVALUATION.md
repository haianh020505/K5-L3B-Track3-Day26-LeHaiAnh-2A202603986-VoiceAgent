# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 97% (32/33)
```

Đo ngày 12/12/2026 với `KB_TOP_K=3`, `KB_MIN_SCORE=0.2`, 33 câu (28 trong phạm vi, 5 ngoài
phạm vi). Câu sai duy nhất: "học phí một tín chỉ năm nay bao nhiêu tiền" (ngoài phạm vi) khớp
nhầm mục rút học phần với điểm 0.25, vì cả hai cùng có từ "học phí".

Quá trình đạt con số này:

| Lần chạy | Thay đổi | Kết quả |
| --- | --- | ---: |
| 1 | KB 28 mục, heading viết theo văn bản quy chế | 67% (22/33) |
| 2 | Thêm từ văn nói vào 10 heading ("ra trường", "đuổi học", "đổi ngành", "mất bằng giỏi"…) | 97% (32/33) |

Vì heading được chỉnh dựa trên chính bộ eval này, 97% đánh giá cao hơn thực tế. Để kiểm tra,
10 câu mới không dùng khi chỉnh (8 trong phạm vi, 2 ngoài phạm vi) chỉ đạt **7/10**. Ba câu sai
đều trả về mục gần nghĩa nhưng không đúng mục mong đợi:

| Câu held-out | Retrieval trả về | Mong đợi |
| --- | --- | --- |
| điểm A cộng là bao nhiêu điểm | Điểm danh vắng mặt bị cộng trừ điểm (khớp chữ "cộng") | Quy đổi điểm chữ |
| được mấy điểm thì trượt môn | Trượt môn có được thi lại không | Điểm đạt học phần |
| vang thi khong ly do thi sao | Hoãn thi khi bị ốm | Điểm liệt (vắng thi không lý do bị điểm 0) |

Bot nhận `KB_TOP_K=3` kết quả nên LLM vẫn có thể thấy mục đúng ở vị trí 2 hoặc 3, nhưng
retrieval từ khoá rõ ràng yếu với từ đồng nghĩa và từ đa nghĩa.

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

Lỗi đã thấy ở bước offline (retrieval):

1. **Retrieval, từ đồng nghĩa văn nói.** Lần chạy đầu chỉ đạt 67% vì người dùng nói "đuổi học",
   "ra trường", "đổi ngành" trong khi quy chế viết "buộc thôi học", "tốt nghiệp", "chuyển chương
   trình". Đã sửa bằng cách thêm từ văn nói vào heading (lên 97%). Đề xuất sửa triệt để: retrieval
   bằng embedding (bài nâng cao A).
2. **Retrieval, từ đa nghĩa.** "A cộng" khớp nhầm "cộng trừ điểm", "học phí một tín chỉ" khớp nhầm
   mục rút học phần. Với câu học phí, LLM vẫn từ chối đúng vì đoạn tài liệu không có mức tiền
   (đã thử bằng text với `gemini-3.5-flash-lite`).

Quan sát ở CP1 (baseline, phiên `64ae3ee2` và `812f2b8b`, ngày 12/12/2026):

3. **Tích hợp LLM, chữ ký thought_signature.** Phiên voice đầu tiên (`812f2b8b`) chết ngay câu
   đầu: Gemini gọi tool đúng nhưng trả HTTP 400 ở lượt sau, Pipecat báo LLM "can no longer do its
   job". Nguyên nhân: Gemini 3.x bắt buộc gửi lại `thought_signature` của tool call, còn
   `OpenAILLMService` (endpoint tương thích OpenAI) làm rơi trường này. Đã sửa bằng provider
   `google` dùng `GoogleLLMService` (commit `2b858e3`). Phiên sau (`64ae3ee2`) chạy đủ.
4. **STT nghe sai từ, LLM vẫn hiểu.** "Ký túc xá" thành "Túc xà", "buộc thôi học" thành "buộc tôi
   học", "thì có được" thành "chỉ có được". Cả ba câu vẫn được trả lời hoặc từ chối đúng.
5. **Từ chối không qua tool.** Với "Túc xà bách khoa ở đâu", LLM từ chối ngay mà không gọi
   `search_knowledge`, trái quy tắc 3 của prompt. Kết quả đúng nhưng không chứng minh được bằng tool.
6. **Tiếng đệm của người dùng cũng ngắt bot.** Người dùng nói "À" (22:47:40) ngay trước khi bot nói,
   câu trả lời về buộc thôi học bị bỏ và bot đáp lại "À" bằng "Mình có thể giúp gì thêm". Đây là
   barge-in đúng thiết kế (mọi tiếng nói của người dùng đều ngắt bot), không phải tiếng loa dội lại,
   nhưng làm mất câu trả lời. Ngắt lời chủ động ("À thôi") hoạt động đúng, transcript ghi
   `interrupted=true`. Đề xuất: chỉ ngắt khi người dùng nói từ 2 từ trở lên.

Giọng đọc Cartesia "Hai - Booking Desk": người dùng đánh giá nghe ổn, không đọc sai số như "9,5".
7. **Câu ngập ngừng không bị cắt** dù `VAD_STOP_SECS=0.2`, vì Pipecat 1.18 còn dùng
   `TurnAnalyzerUserTurnStopStrategy` để quyết định người dùng đã nói xong chưa.

Latency CP1 (người dùng cảm nhận, từ lúc ngừng nói đến lúc bot nói, `python -m voice_agent.latency`, 7 lượt):
trung bình 2,14s, trung vị 1,89s, lớn nhất 4,68s. Lượt 4,68s là câu ngập ngừng: smart turn đoán câu chưa xong và chờ
3s im lặng trước khi chốt. Phần còn lại của mỗi lượt: hai lần gọi LLM khi có tool (TTFB khoảng 0,6s mỗi lần), STT khoảng
0,5s, TTS khoảng 0,18s.

Lỗi khi hỏi đủ bộ câu bằng giọng nói ở CP5: TODO
