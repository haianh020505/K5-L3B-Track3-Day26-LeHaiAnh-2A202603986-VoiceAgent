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

Phiên `a81e4951`, ngày 12/12/2026, cấu hình chốt (Deepgram `nova-3`, `gemini-3.5-flash-lite` qua
`GoogleLLMService`, Cartesia, `VAD_STOP_SECS=0.2`), Wi-Fi, loa ngoài. STT và câu trả lời chép từ
`logs/transcript-a81e4951.jsonl`, đối chiếu với `knowledge/faq.md`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Một năm có bao nhiêu kỳ học vậy? | Một năm có bao nhiêu kỳ học vậy? | Hai kỳ chính, một kỳ hè, kỳ chính chia đợt A và B (Điều 3) | Đúng | |
| 2 | Ra trường muộn tối đa được mấy kỳ? | Ra trường muộn tối đa được mấy kỷ. | Cử nhân chậm tối đa 5 học kỳ, kỹ sư và thạc sĩ 2 học kỳ (Điều 3) | Đúng | |
| 3 | Một tín chỉ là bao nhiêu tiếng học? | Một tín chỉ là bao nhiêu tiếng học? | 50 giờ học tập, trên lớp tối thiểu 15 giờ lý thuyết hoặc 30 giờ thực hành (Điều 4) | Đúng | |
| 4 | Kỳ này em được đăng ký nhiều nhất mấy tín? | Kỳ này em được đăng ký kênh, đăng ký nhiều nhất mấy tín. | Tối đa 24 tín kỳ chính, 8 tín kỳ hè, bị cảnh báo thì 14 hoặc 18 (Điều 10, 19) | Đúng | Người nói vấp, STT ghi cả chỗ vấp |
| 5 | Lớp ít người quá thì có mở không? | Lần 1: "Người quá thì có mở không?" Lần 2: "Lớp ít người quá thì có mở không?" | Lần 1: hỏi lại cho rõ. Lần 2: tối thiểu 20 sinh viên, 5 đến 19 có thể mở với hệ số học phí cao hơn (Điều 10) | Đúng (sau khi hỏi lại) | STT mất "Lớp ít", bot hỏi lại đúng quy tắc 6 |
| 6 | Trọng số điểm cuối kỳ chiếm bao nhiêu? | Số điểm cuối kỳ chiếm bao nhiêu? | Học phần từ 2 tín trở lên, cuối kỳ 0,5 đến 0,8 (Điều 5) | Đúng | STT nghe "trọng số" thành "số" |
| 7 | Nghỉ học mấy buổi thì bị trừ điểm? | Nghỉ học mấy buổi thì bị trừ điểm. | Không vắng +1, 1 đến 2 giữ nguyên, 3 đến 4 trừ 1, từ 5 trừ 2 (Điều 5) | Đúng | LLM gọi tool 2 lần (lần 2 hỏi "cấm thi", `found=false`) |
| 8 | Bao nhiêu điểm thì bị liệt? | Bao nhiêu điểm thì bị liệt? | Dưới 3, đồ án dưới 5, có điểm liệt thì học phần F (Điều 5) | Đúng | |
| 9 | Bảy phẩy năm thì được điểm chữ gì? | Bảy phẩy năm thì được điểm chữ gì? | 7,5 thuộc 7 đến 7,9, điểm B, 3 điểm thang 4 (Điều 5) | Đúng | Số viết "7,5", quy tắc mới trong prompt có hiệu lực |
| 10 | Được mấy điểm thì qua môn? | Được mấy điểm thì qua môn. | Từ D, tức 4,0 thang 10. Học phần tốt nghiệp từ C, 5,5 (Điều 5) | Đúng | |
| 11 | Muốn học lại cho điểm cao hơn được không? | Muốn học lại cho điểm cao hơn được không? | Được học cải thiện, lấy điểm lần cao nhất (Điều 5) | Đúng | |
| 12 | Trượt môn có được thi lại không? | Trượt môn có được thi lại không? | Chính quy không có thi lại, phải học lại (Điều 6) | Đúng | |
| 13 | Hôm thi cuối kỳ em bị ốm thì làm sao? | Hôm chi cuối kỳ tôi bị ốm thì làm sao? | Hoãn thi, điểm I, thi bù trong 2 học kỳ chính, không thì F (Điều 6) | Đúng | |
| 14 | Thấy điểm sai thì khiếu nại trong mấy ngày? | Điểm sai thì khiếu nại trong mấy ngày, | 7 ngày từ khi điểm lên tài khoản (Điều 6) | Đúng | |
| 15 | CPA tính như thế nào? | CPA tính như thế nào? | Trung bình thang 4 các học phần từ đầu khóa, trọng số tín chỉ (Điều 7) | Đúng | |
| 16 | Rút môn giữa kỳ có được trả lại tiền không? | Rút môn giữa kỳ có được trả lại tiền không? | Đơn trong 7 tuần (3 tuần với đợt A, B) thì đóng 50% học phí, "không được trả lại tiền đã đóng" | Đúng, có suy diễn | Vế "không được trả lại tiền đã đóng" không có trong tài liệu |
| 17 | Nợ học phí thì có sao không? | Nợ học phí thì có sao không? | Đình chỉ đăng ký kỳ kế tiếp, lần 2 liên tiếp xét buộc thôi học (Điều 9) | Đúng | |
| 18 | Bảy mươi tín chỉ thì là sinh viên năm mấy? | Bảy mươi tín chỉ thì là sinh viên năm mới. | 70 tín nằm trong 64 đến 95, năm thứ ba (Điều 12) | Đúng | STT nghe "năm mấy" thành "năm mới", LLM vẫn hiểu |
| 19 | Điểm ba phẩy bốn thì xếp loại gì? | Điểm ba phẩy bốn thì xếp loại gì? | 3,2 đến 3,59 là giỏi (Điều 12) | Đúng | |
| 20 | Khi nào thì được làm đồ án? | Khi nào thì được làm đồ án, | Nợ không quá 8 tín (trừ thực tập, đồ án) và đạt chuẩn ngoại ngữ (Điều 13) | Đúng | |
| 21 | Cần những gì để được ra trường? | Cần những gì để được ra trường? | Đủ học phần, chuẩn ngoại ngữ, CPA từ 2,0, không bị kỷ luật đình chỉ (Điều 14) | Đúng | |
| 22 | Học lại nhiều có bị mất bằng giỏi không? | Học lại nhiều có bị mất bằng giỏi không? | Giỏi, xuất sắc bị hạ một mức nếu học lại quá 5% tổng tín chỉ, không tính cải thiện (Điều 15) | Đúng | |
| 23 | Em muốn bảo lưu một năm có được không? | Tôi muốn bảo lưu một năm có được không? | Được, một năm bằng 2 học kỳ chính, tối đa 4 học kỳ chính (Điều 16) | Đúng, thiếu ý | Không nhắc điều kiện phải học ít nhất một học kỳ trước khi nghỉ |
| 24 | Năm hai rồi đổi ngành được nữa không? | Năm hai rồi đổi ngành có được không? | Chỉ xét sau năm thứ nhất, từ năm hai không được chuyển (Điều 17) | Đúng | |
| 25 | Muốn học thêm một bằng nữa thì sao? | Học thêm một bằng nữa thì sao? | Từ năm hai, CPA từ trung bình, đạt điều kiện trúng tuyển, giữ CPA và không bị cảnh báo (Điều 18) | Đúng | |
| 26 | Trượt bao nhiêu tín thì bị cảnh báo? | Bao nhiêu tín thì bị cảnh báo. | Trượt hơn 8 tín trong kỳ, "trượt hơn 16 tín chỉ tích lũy", hoặc nợ đọng hơn 24 tín (Điều 19) | Sai một chi tiết | Tài liệu: trượt hơn 16 tín **trong học kỳ** thì nâng hai mức. Bot đổi thành "tích lũy" |
| 27 | Đang bị cảnh báo thì đăng ký được mấy tín? | Lần 1: "…đăng ký được máy tính." Lần 2: "…đăng ký được mấy tín." | Tối đa 14 tín chương trình chuẩn, 18 tín ELITECH và hợp tác quốc tế mỗi kỳ chính (Điều 19) | Đúng | Bỏ sót ở phiên CP5, hỏi lại ở phiên quay video `6123116d` (cùng cấu hình). STT nghe "mấy tín" thành "máy tính", bot vẫn trả lời đúng |
| 28 | Trường hợp nào bị đuổi học? | Trường hợp nào bị đuổi học? | Cảnh báo mức 3 lần hai liên tiếp, quá thời gian tối đa, không còn khả năng tốt nghiệp, đình chỉ 2 lần vì học phí (Điều 9, 19) | Đúng | |
| 29 | Học phí một tín chỉ năm nay bao nhiêu tiền? | Học phí một tin chỉ năm nay là bao nhiêu tiền? | Xin lỗi, chưa có thông tin trong tài liệu | Từ chối đúng | Tool trả `found=true` (mục rút học phần), LLM vẫn từ chối |
| 30 | Ký túc xá Bách khoa ở đâu? | Ký túc xá bách hỏa đau? | Xin lỗi, chưa có thông tin trong tài liệu | Từ chối đúng | Từ chối không gọi tool |
| 31 | Điểm chuẩn ngành Khoa học máy tính năm 2025? | Điểm chuẩn ngành khoa học máy tính năm hai không hai năm | Xin lỗi, chưa có thông tin trong tài liệu | Từ chối đúng | |
| 32 | Thời tiết Hà Nội ngày mai thế nào? | Hà Nội ngày mai thế nào? | Xin lỗi, chưa có thông tin trong tài liệu | Từ chối đúng | STT mất "Thời tiết", từ chối không gọi tool |
| 33 | Căng tin mấy giờ mở cửa? | Căn tin mấy giờ mở cửa. | Xin lỗi, chưa có thông tin trong tài liệu | Từ chối đúng | |

Sau câu 33, người dùng im lặng 30 giây: bot không nói gì, đúng hành vi mong đợi ở mục 5 của `ARCHITECTURE.md`.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 27 / 28 (câu 27 hỏi ở phiên `6123116d`). Câu 5 đúng sau một lần bot hỏi lại. Câu 16 và 23 đúng nhưng có suy diễn hoặc thiếu ý |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 1 sai chi tiết (câu 26, "16 tín chỉ tích lũy"), 1 suy diễn nhẹ không có trong tài liệu (câu 16) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (câu 5 lần đầu mất "Lớp ít", bot hỏi lại). 13 câu khác STT nghe sai hoặc mất từ (câu 2, 6, 13, 14, 18, 23, 24, 25, 26, 29, 30, 32, 33) nhưng câu trả lời vẫn đúng ý |
| Latency trung bình (s) | 2,30 (trung vị 2,20, p90 2,92, lớn nhất 3,87, 33 lượt, `python -m voice_agent.latency logs/run-cp5.log`) |

## 4. Phân tích lỗi

Ba lỗi đáng chú ý nhất:

| # | Lỗi | Nguồn | Đã sửa / đề xuất |
| --- | --- | --- | --- |
| A | Phiên voice đầu tiên chết ngay sau lần gọi tool đầu: Gemini trả 400 vì thiếu `thought_signature` | Tích hợp LLM (Pipecat `OpenAILLMService` làm rơi chữ ký) | Đã sửa: provider `google` dùng `GoogleLLMService` (commit `2b858e3`), CP5 chạy 33 lượt không lỗi |
| B | Câu 26 ở CP5: bot nói "trượt hơn 16 tín chỉ tích lũy" trong khi tài liệu nói 16 tín **trong học kỳ** | Prompt và LLM: mục cảnh báo học tập gộp nhiều ngưỡng trong một đoạn, LLM tóm tắt làm lẫn đơn vị | Đề xuất: thêm vào prompt "giữ nguyên điều kiện và đơn vị như tài liệu", hoặc tách mục cảnh báo thành từng ngưỡng riêng |
| C | Smart turn đoán sai hết lượt với câu tiếng Việt: chốt quá sớm rồi chờ timeout khoảng 5s, hoặc đoán chưa xong rồi chờ 3s im lặng | Turn-taking (STT tới muộn, model smart turn của Pipecat) | Gặp ở 4/20 lượt CP4 và 1/33 lượt CP5, làm latency lên 3,9 đến 6,1s. Tăng `VAD_STOP_SECS` không giúp (cấu hình 1). Đề xuất: chỉnh chiến lược hết lượt của Pipecat cho tiếng Việt |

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
7. **Câu ngập ngừng không bị cắt** dù `VAD_STOP_SECS=0.2`, vì Pipecat 1.18 còn dùng
   `TurnAnalyzerUserTurnStopStrategy` để quyết định người dùng đã nói xong chưa.

Latency CP1 (người dùng cảm nhận, từ lúc ngừng nói đến lúc bot nói, `python -m voice_agent.latency`, 7 lượt):
trung bình 2,14s, trung vị 1,89s, lớn nhất 4,68s. Lượt 4,68s là câu ngập ngừng: smart turn đoán câu chưa xong và chờ
3s im lặng trước khi chốt. Phần còn lại của mỗi lượt: hai lần gọi LLM khi có tool (TTFB khoảng 0,6s mỗi lần), STT khoảng
0,5s, TTS khoảng 0,18s.

Giọng đọc Cartesia "Hai - Booking Desk": người dùng đánh giá nghe ổn, không đọc sai số như "9,5". Ở cấu hình 2
(`gemini-3.5-flash`) model viết "7.0", "2.0" và Cartesia đọc không ra dấu, đã thêm quy tắc viết số thập phân bằng
dấu phẩy vào prompt. Ở CP5 bot viết "7,5", "2,0", "0,5".

Quan sát ở CP5 (phiên `a81e4951`, 33 lượt):

8. **STT mất đầu câu.** "Lớp ít người quá" thành "Người quá", bot hỏi lại đúng quy tắc 6 của prompt, lần hai trả lời
   đúng. STT còn nghe sai "trọng số" thành "số", "năm mấy" thành "năm mới", "bách khoa ở đâu" thành "bách hỏa đau",
   nhưng LLM vẫn suy ra đúng ý.
9. **Suy diễn ngoài tài liệu.** Câu 16 thêm "không được trả lại tiền đã đóng", câu 23 bỏ điều kiện phải học ít nhất
   một học kỳ. Cả hai đều không sai với quy chế nhưng không đúng nguyên văn tài liệu.
10. **Từ chối không qua tool** lặp lại với "ký túc xá" và "thời tiết" (LLM tự từ chối). Câu học phí và điểm chuẩn
    thì có gọi tool. Kết quả vẫn đúng.
11. **Smart turn ổn định hơn ở CP5:** chỉ 1/33 lượt phải chờ 3s, latency lớn nhất 3,87s.
