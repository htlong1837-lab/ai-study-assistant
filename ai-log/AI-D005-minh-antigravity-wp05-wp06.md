# Nhật ký sử dụng AI - Tương tác AI-D005

| Trường thông tin | Nội dung |
| :--- | :--- |
| **Mã tương tác** | AI-D005 |
| **Thời gian** | 14/11/2026, 19:45 |
| **Công cụ AI** | Google Antigravity (VS Code Extension) |
| **Mục đích** | Triển khai WP-05 (Ẩn danh thông tin cá nhân PII & Tóm tắt email học tập) và WP-06 (Quét an toàn URL offline bằng luật heuristic). |
| **Prompt đầy đủ** | `Hỗ trợ viết phần WP-05 vs WP-06 cho Module D (ai-study-assistant), gồm 4 đầu việc chính: viết redact.py dùng regex che sạch PII (email, sđt VN, MSSV); viết summarizer.py tóm tắt mail học tập (tối đa 150 ký tự) nhưng nhớ "chặn tại cổng" — mail độc hại là block cứng ko gọi LLM, mail ko pải học tập thì trả rỗng, trước khi đẩy lên LLM phải che PII trc vs có fallback offline (cắt 2 câu đầu) phòng khi mất mạng/API toang; viết url_scanner.py quét link offline bằng heuristic để bắt mấy link trỏ thẳng IP hay link rút gọn (SUSPICIOUS) vs link fake trường ĐH VN/lừa đảo (MALICIOUS); cuối cùng là viết full unit test chạy offline 100% (dùng mock LLM) để check hết đống trên. Chú ý đọc kỹ contracts.py, models.py, urls.py cho khớp 100% kiểu dữ liệu, tuyệt đối cấm đụng vào contracts.py, xong xuôi thì chạy pytest bao h pass xanh lè hết là ok` |
| **Phản hồi đầy đủ** | Sinh mã nguồn cho `modules/email_security/redact.py`, `modules/email_security/summarizer.py`, `modules/email_security/url_scanner.py` cùng 2 bộ kiểm thử `tests/email_security/test_redact_summarizer.py` và `tests/email_security/test_url_scanner.py`. |
| **Nhận xét, đánh giá** | - **Ưu điểm:** Tuân thủ nghiêm ngặt quy tắc "Chặn tại cổng" (không gửi email độc sang LLM), che đủ email/SĐT/MSSV trước khi tóm tắt và có bộ luật heuristic phát hiện domain mạo danh trường học.<br>- **Hạn chế:** Danh sách tên miền trường học và domain rút gọn cần được cập nhật mở rộng thêm nếu gặp trường hợp mới. |
| **Nội dung được sử dụng** | Tiếp thu toàn bộ logic regex ẩn danh PII, luồng chặn tóm tắt email độc, bộ luật quét URL heuristic và các ca kiểm thử unit test. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Kiểm tra đối chiếu kiểu trả về `UrlFinding` và `Reason` khớp với `modules/email_security/models.py`; bổ sung thêm kịch bản fallback offline khi LLM gặp lỗi kết nối. |
| **Cách kiểm chứng** | Chạy `pytest tests/email_security/ -v` và `pytest` toàn bộ dự án để xác nhận tất cả test case pass xanh 100% ở chế độ offline. |
| **Kết quả áp dụng** | Hoàn thành WP-05 và WP-06, sẵn sàng chuyển sang WP-08 (Quét file đính kèm) và WP-07 (VirusTotal API). |
