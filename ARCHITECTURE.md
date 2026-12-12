# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Âm thanh từ micro trình duyệt đi qua WebRTC (`localhost:7860/client`) vào pipeline Pipecat.
Silero VAD quyết định khi nào người dùng nói xong, Deepgram chuyển giọng nói thành chữ, Gemini
(`GoogleLLMService`) đọc câu hỏi và gọi tool `search_knowledge` để lấy đoạn quy chế liên quan, Cartesia đọc câu trả
lời thành giọng nói và gửi ngược về trình duyệt. Mỗi lượt người dùng và bot được ghi vào
`logs/transcript-<session>.jsonl` (`src/voice_agent/transcript.py`).

```text
Mic ─► WebRTC ─► Silero VAD ─► Deepgram STT ─► Gemini LLM ◄──► search_knowledge (knowledge/faq.md)
                                                    │
Loa ◄── WebRTC ◄──────────────── Cartesia TTS ◄─────┘
                                                    └──► logs/transcript-*.jsonl
```

**Domain:** Quy chế đào tạo đại học của Đại học Bách khoa Hà Nội, ban hành kèm Quyết định
4600/QĐ-ĐHBK ngày 09/06/2023 ([nguồn PDF](https://soict.hust.edu.vn/qcdtdh_2023)).

**Người dùng mục tiêu:** sinh viên đại học hệ chính quy của ĐHBK Hà Nội cần tra nhanh quy định
học vụ bằng giọng nói.

**Phạm vi câu hỏi:** 28 mục lấy từ Chương I và II của quy chế: học kỳ, tín chỉ, đăng ký học
phần, cách tính điểm và quy đổi điểm, thi và phúc tra, GPA/CPA, học phí khi rút môn, xếp hạng
năm học và học lực, đồ án và điều kiện tốt nghiệp, nghỉ học tạm thời, chuyển ngành, song bằng,
cảnh báo học tập và buộc thôi học. Ngoài phạm vi: mức học phí cụ thể, học bổng, ký túc xá,
điểm chuẩn, chương trình kỹ sư, thạc sĩ, tiến sĩ, và mọi chủ đề không thuộc quy chế.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-3` | `STT_MODEL=` (để trống = `nova-3`, mặc định trong `config.py`), `AGENT_LANGUAGE=vi` | Có free credit khi đăng ký, streaming nhanh, hỗ trợ tiếng Việt. Không dùng OpenAI vì cần nạp tiền |
| LLM | Google Gemini `gemini-3.5-flash-lite` qua `GoogleLLMService` của Pipecat (`LLM_PROVIDER=google`, provider thêm vào `services.py`) | `GOOGLE_API_KEY`, `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Free tier. Ban đầu đi qua endpoint tương thích OpenAI (`LLM_BASE_URL`), nhưng lần chạy voice đầu tiên chết ở lượt sau tool call: Gemini 3.x trả 400 "Function call is missing a thought_signature" vì `OpenAILLMService` làm rơi trường `extra_content.google.thought_signature`. `GoogleLLMService` giữ chữ ký này. `gemini-2.5-flash` và `gemini-2.5-flash-lite` trả 404 với tài khoản mới. `gemini-3.5-flash` có thinking ẩn và gọi tool lặp ở lượt hai |
| TTS | Cartesia (model mặc định của Pipecat) | `TTS_VOICE=311de63c-7fb4-4a21-b920-a006550b3c98` ("Hai - Booking Desk", `language=vi` theo API Cartesia) | Gói free, có giọng tiếng Việt. Lưu ý `TTS_SPEED` và `TTS_INSTRUCTIONS` chỉ áp dụng cho OpenAI, `services.py` không truyền sang Cartesia |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giữ mặc định sau CP4: VAD 0.6 không giảm lần cắt lời nào, chỉ chậm hơn (mục 4). Hết lượt thực tế do smart turn của Pipecat quyết định |
| Knowledge base | `knowledge/faq.md`, 28 mục, trích từ QĐ 4600/QĐ-ĐHBK (2023), mỗi câu trả lời ghi số Điều | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm kiếm từ khoá có IDF, không dấu. Retrieval offline 97% (32/33) trên bộ eval, 7/10 trên bộ held-out (xem `docs/EVALUATION.md`) |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt, tối đa 3 câu
  ngắn, không markdown hay ký hiệu vì câu trả lời được đọc thành giọng nói; mọi câu hỏi kiến
  thức phải gọi `search_knowledge` trước và chỉ dùng thông tin tool trả về.
- **Khi nào gọi tool:** mọi câu hỏi kiến thức. Câu chào, cảm ơn, tạm biệt thì trả lời trực tiếp.
- **`found=false`:** tool trả về danh sách rỗng khi không có mục nào đạt `KB_MIN_SCORE`, nên LLM
  không có dữ liệu để bịa. Prompt yêu cầu nói đúng câu "Xin lỗi, mình chưa có thông tin này trong
  tài liệu." rồi gợi ý chủ đề khác.
- **Retrieval trả về mục sai:** với câu "học phí một tín chỉ năm nay bao nhiêu tiền", retrieval
  trả `found=true` với mục về rút học phần (điểm 0.25). Khi thử gọi thật bằng text,
  `gemini-3.5-flash-lite` vẫn từ chối vì đoạn tài liệu không chứa mức học phí. Lớp prompt chặn
  được lỗi của lớp retrieval trong trường hợp này.
- **Tránh trả lời ngoài tài liệu:** KB chỉ chứa nội dung trích từ quy chế, kèm số Điều để đối
  chiếu. `temperature=0.3` để giảm câu trả lời sáng tác.
- **Log:** transcript chỉ ghi text từng lượt (`ts`, `session`, `role`, `text`, `interrupted`),
  không ghi audio, không ghi API key. `logs/*` nằm trong `.gitignore`. `voice-agent check` che key
  khi in cấu hình. Không yêu cầu người dùng nói họ tên hay MSSV.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

Baseline của bài này không phải `.env.example` (cấu hình OpenAI cần trả phí), mà là cấu hình
miễn phí ở mục 2. Mỗi cấu hình chỉ đổi một nhóm tham số so với baseline.

Cách đo: mỗi cấu hình hỏi cùng 5 câu (cảnh báo học tập, số tín chỉ tối đa, "bảy phẩy năm", điều kiện ra trường,
học phí một tín chỉ). Latency là thời gian người dùng cảm nhận, từ lúc ngừng nói đến lúc bot bắt đầu nói, tính bằng
`python -m voice_agent.latency logs/run-cfg<N>.log` (`src/voice_agent/latency.py`, test ở `tests/test_latency.py`): mốc
ngừng nói là lần VAD báo im lặng cuối cùng của lượt trừ `VAD_STOP_SECS`, mốc kết thúc là `Bot started speaking`. Cách đo
ban đầu tính từ `User stopped speaking` và bỏ sót thời gian smart turn chờ (tới 3s), làm một lượt 5,90s hiện thành 0,89s.
Số lần bị cắt lời do người nói đếm. Mỗi cấu hình chỉ có 5 lượt, chênh lệch dưới khoảng 0,3s coi như không phân biệt được.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: Deepgram `nova-3`, `gemini-3.5-flash-lite`, Cartesia, `VAD_STOP_SECS=0.2` | 2,80 (trung vị 2,12) | 0 | 5 / 5 | Lượt 1 mất 6,12s: smart turn chốt "nói xong" sau "Trượt bao nhiêu", phần cuối câu tới muộn mở lượt mới theo transcription, chờ timeout khoảng 5s. Bốn lượt còn lại 1,57 đến 2,13s. Mỗi lượt gọi LLM hai lần (TTFB 0,43 đến 0,98s), STT khoảng 0,5s, TTS khoảng 0,19s |
| 1 | `VAD_STOP_SECS=0.6` | 2,83 (trung vị 2,33) | 0 | 5 / 5 | Trung vị chậm hơn baseline 0,21s, dưới ngưỡng nhiễu, không cắt lời ít hơn vì baseline cũng 0 lần. Lượt 2 mất 5,12s: smart turn đoán câu chưa xong và chờ 3s im lặng. Pipecat cảnh báo stop_secs 0.6 khác mức khuyến nghị 0.2 và bỏ thời gian chờ STT, TTFB của Deepgram tăng từ khoảng 0,5s lên khoảng 0,92s |
| 2 | `LLM_MODEL=gemini-3.5-flash` | 6,79 (trung vị 8,44) | 0 | 5 / 5 nội dung, cả 5 câu bị đọc lặp | LLM TTFB 3 đến 16s (câu đầu 15,85s, người dùng phải hỏi "Alo"). Mỗi câu trả lời được gửi sang TTS hai lần nên bot đọc lặp, chưa rõ nguyên nhân, không gặp với `flash-lite`. Model viết số thập phân bằng dấu chấm ("7.0", "2.0"), Cartesia đọc không ra; `flash-lite` viết "7,9", "hai phẩy không". Loại cấu hình này |
| 3 | `STT_MODEL=nova-2` | 2,50 (trung vị 1,99) | 0 | 5 / 5 | Trung vị nhanh hơn baseline 0,13s, dưới ngưỡng nhiễu. STT nghe chuẩn cả câu 3/5, bằng baseline (`nova-3` ở cấu hình 0 và 1: 3/5 và 2/5), lỗi kiểu "tuổi đa", "tiền chỉ". Lượt 3 mất 4,79s do smart turn chờ 3s. STT TTFB khoảng 0,40 đến 0,46s |

Kết luận cấu hình chốt và trade-off: giữ **cấu hình 0 (baseline)**, thêm một quy tắc vào system prompt: viết số thập phân bằng
dấu phẩy ("7,5", "2,0"), vì Cartesia không đọc được "7.0" (thấy ở cấu hình 2).

- Cấu hình 1 (VAD 0.6) chậm hơn ở trung vị mà không giảm lần cắt lời nào (baseline đã là 0). Câu ngập ngừng không bị cắt ngay cả
  với VAD 0.2 vì Pipecat 1.18 dùng smart turn để quyết định hết lượt, nên tăng VAD chỉ cộng thêm thời gian chờ.
- Cấu hình 2 (`gemini-3.5-flash`) chậm gấp khoảng 3 lần và đọc lặp mọi câu trả lời. Loại.
- Cấu hình 3 (`nova-2`) không khác baseline vượt ngưỡng nhiễu, cả về latency lẫn độ chính xác STT trên 5 câu. Giữ `nova-3`,
  model mặc định của `config.py`.
- Trade-off còn lại không nằm ở tham số `.env`: smart turn đoán sai hết lượt với câu tiếng Việt ở 4/20 lượt (chốt quá sớm rồi
  chờ timeout khoảng 5s, hoặc đoán chưa xong rồi chờ 3s im lặng), làm latency lên 4,7 đến 6,1s. Mỗi lượt có tool còn cần hai lần
  gọi LLM, khoảng 1,2s. Hướng giảm tiếp: chỉnh hoặc thay chiến lược hết lượt của Pipecat cho tiếng Việt, và cho LLM trả lời
  luôn câu chào hỏi không cần tool.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có. Voice: "ký túc xá" (CP1) và "học phí một tín chỉ" ở cả 4 cấu hình CP4 đều bị từ chối |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 trong system prompt) | Có một phần: STT nghe sai "Túc xà", "buộc tôi học", "tiến chỉ", "tuổi đa" nhưng LLM vẫn hiểu và trả lời đúng, chưa gặp câu mơ hồ tới mức bot phải hỏi lại |
| Người dùng ngắt lời | Bot dừng nói ngay, nghe câu mới (`ALLOW_INTERRUPTIONS=true`). Transcript ghi `interrupted=true` cho lượt bị cắt | Có (CP1, phiên `64ae3ee2`): bot dừng sau "Sinh viên bị buộc thôi học khi bị". Một tiếng "À" của người dùng cũng đủ ngắt bot |
| Provider lỗi 401/429/timeout | Key sai bị chặn từ lúc khởi động bằng `voice-agent check --online`. Lỗi lúc chạy thì Pipecat log lỗi, lượt đó không có câu trả lời, người dùng hỏi lại | 401: có, `check --online` xác nhận 3 key hợp lệ. Gemini từng trả 503 "high demand" khi thử bằng text. Lúc chạy voice (phiên `812f2b8b`): lỗi 400 làm Pipecat đánh dấu LLM "can no longer do its job", bot im lặng đến hết phiên, người dùng phải kết nối lại |
| Người dùng im lặng lâu | Bot chờ, không tự nói (chưa làm bài nâng cao D) | Có (CP5, phiên `a81e4951`): người dùng im lặng 30 giây sau câu cuối, bot không nói gì |

## 6. Reproducibility

- Python 3.13.16, `pipecat-ai` 1.18.0 (extra `google`), `google-genai` 3.9.0, `deepgram-sdk` 7.23.0 (cài bằng `pip install -e ".[dev]"`).
- Model: Deepgram `nova-3`, Gemini `gemini-3.5-flash-lite`, Cartesia (model mặc định của Pipecat 1.18.0), Silero VAD.
- Lệnh: `voice-agent check --online`, `voice-agent eval`, `voice-agent run`, rồi mở `http://localhost:7860/client` trên Chrome.
- Máy: Windows 10 (10.0.19045), CPU Intel 64-bit.
- Mạng Wi-Fi, loa ngoài (không dùng tai nghe) khi đo latency ở CP1, CP4 và CP5. Dù dùng loa ngoài, không thấy lần nào bot tự ngắt vì nghe tiếng của chính nó.
