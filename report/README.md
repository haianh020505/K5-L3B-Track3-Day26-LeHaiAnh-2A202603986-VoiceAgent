# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Lê Hải Anh, 2A202603986
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Quy chế đào tạo đại học của Đại học Bách khoa Hà Nội (QĐ 4600/QĐ-ĐHBK, 09/06/2023)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1Y4I671s4hMsJ-LlxPQ-L4GR-R8erv0Xk/view?usp=sharing

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Đọc hiểu đề và codebase; tìm và trích văn bản quy chế từ PDF; viết `knowledge/faq.md` và `eval/questions.json`; chạy `voice-agent eval` và chỉnh heading; cấu hình `.env` và đổi cấu hình giữa các lần tuning; debug lỗi 400 `thought_signature` và thêm provider `google` (`services.py`, `config.py`, `cli.py`, test); viết `src/voice_agent/latency.py` và test để tính latency từ log; thêm quy tắc số thập phân vào prompt; đọc log và transcript để tổng hợp số liệu vào `ARCHITECTURE.md` và `docs/EVALUATION.md` |
| (tự làm) | Hỏi bot bằng giọng nói, đo latency, lấy transcript, quay video demo. Mọi số liệu latency và kết quả bằng giọng nói được đo thật, không do AI tạo |

Không dùng AI thì ghi "Không sử dụng".
