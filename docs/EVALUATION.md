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

Lỗi khi hỏi bằng giọng nói (STT, prompt, TTS): TODO
