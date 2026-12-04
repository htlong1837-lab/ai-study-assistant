# Báo cáo Module D — Email và Bảo mật

## Kiến trúc và cổng an toàn

`process_email` parse `.eml`, trích URL/tệp đính kèm, quét heuristic offline, tra VirusTotal cho mục `SUSPICIOUS` khi có API key, tổng hợp trạng thái rồi mới phân loại và tóm tắt. `SAFE < SUSPICIOUS < MALICIOUS`; phishing nâng email tối thiểu lên `SUSPICIOUS`. LLM chỉ ảnh hưởng nhãn/tóm tắt, không thể hạ trạng thái từ scanner. Email `MALICIOUS` không được chuyển; tệp độc không tạo `SafeAttachment`. Email `SUSPICIOUS` cần người dùng xác nhận và cổng `can_forward` vẫn từ chối `MALICIOUS`.

## Trích xuất và ẩn danh

Parser dùng thư viện `email` của Python, ưu tiên `text/plain`, trích link HTML và lưu tệp với tên đã làm sạch cùng SHA-256. Trước khi gửi nội dung email cho summarizer, `redact_pii` che email, số điện thoại Việt Nam và MSSV. Summary chỉ chạy cho email học tập `SAFE` và giới hạn 150 ký tự; lỗi LLM dùng fallback nội dung đã che PII.

## Bộ phân loại

TF-IDF kết hợp unigram/bigram và character n-gram với Logistic Regression là bộ phân loại mặc định chạy offline. Phương pháp này có độ trễ thấp, tái lập được và không cần mạng hay API, nhưng phụ thuộc vào chất lượng và độ phủ của dữ liệu gán nhãn.

## Heuristic, VirusTotal v3 và cache

URL được chuẩn hóa trước khi tra; chỉ URL `SUSPICIOUS` được gửi tra cứu. Tệp chỉ được tra theo SHA-256, không upload nội dung. `VirusTotalClient` áp dụng giới hạn tần suất và cache SQLite TTL; lỗi/404 không được coi là xác nhận sạch. Kết quả sạch không được hạ tín hiệu heuristic hiện có. Khi thiếu key hoặc gặp lỗi, scanner giữ kết quả offline và trạng thái chưa đủ kết luận ở `SUSPICIOUS`.

## Kết quả đánh giá mô phỏng

Ngày chạy: 2026-11-20. Bộ dữ liệu mô phỏng ẩn danh gồm 60 email (10 mẫu mỗi nhãn: coursework, announcement, schedule, phishing, spam, other). Dữ liệu được lưu ở `eval/module_d_samples.jsonl`; đây là template mô phỏng, không phải email thu thập từ người dùng.

## Phân loại email

| Phương pháp | Macro-F1 | Ghi chú |
|---|---:|---|
| TF-IDF word/char + `sklearn.linear_model.LogisticRegression` (Stratified 5-fold) | 0.502 | Đánh giá out-of-fold |

Phishing TF-IDF (precision 0.250, recall 0.300) được tính trên cùng bộ template mô phỏng; đây không phải ước lượng trên email thực tế.

## Phát hiện an toàn

| Tác vụ | Precision | Recall | Bộ kiểm tra |
|---|---:|---:|---|
| Email phishing | 0.250 | 0.300 | 60 email mô phỏng |
| URL độc/nghi ngờ | 1.000 | 1.000 | 60 URL kiểm tra |
| Tệp giả mạo/thực thi | 1.000 | 1.000 | 60 tệp tổng hợp |

Scanner URL/file đo theo bộ ca tổng hợp có nhãn kỳ vọng. VirusTotal không được gọi trong lần đánh giá này; kết quả heuristic offline được kiểm tra riêng.

## Khảo sát giải pháp hiện có

*Tra cứu ngày 02/12/2026 trên [Google Help Center](https://support.google.com). Tính năng và điều kiện gói tài khoản có thể thay đổi theo thời điểm và loại tài khoản.*

Trước khi xây dựng Module D, nhóm khảo sát hai giải pháp phổ biến mà sinh viên thường sử dụng trực tiếp trong hộp thư hằng ngày:

### 1. Bộ lọc Gmail (Gmail Filters & Spam/Phishing Protection)

- **Ưu điểm:**
  - Tích hợp sẵn, miễn phí, độ ổn định cao và lọc thư rác/lừa đảo đại trà tốt nhờ cơ sở dữ liệu toàn cầu của Google.
  - Cho phép người dùng tự tạo luật (Filter) theo người gửi, từ khóa, tiêu đề hoặc tệp đính kèm để tự động gắn nhãn, lưu trữ hoặc chuyển tiếp thư.
- **Hạn chế đối với bài toán học tập:**
  - Luật lọc mang tính tĩnh (khớp theo điều kiện từ khóa/người gửi cố định), người dùng phải tự thiết lập và bảo trì thủ công cho từng môn học hoặc giảng viên.
  - Không tự động phân biệt ngữ nghĩa giữa thông báo bài tập (`assignment`), lịch học (`schedule`) và thông báo chung (`announcement`), cũng không có cơ chế bàn giao dữ liệu có cấu trúc sang công cụ trích xuất hạn nộp hay lập lịch.
  - Với các email lừa đảo nhắm mục tiêu hẹp (giả mạo tên miền trường đại học trong nước hoặc đính kèm tệp giả mạo định dạng/script), người dùng vẫn cần cảnh báo chi tiết theo ngữ cảnh (lý do nghi ngờ cụ thể, defang URL, mã băm SHA-256) trước khi cho phép xử lý tiếp.

### 2. Gemini trong Gmail (Google Workspace AI)

- **Ưu điểm:**
  - Tóm tắt chuỗi email dài và hỗ trợ soạn thảo/chỉnh sửa thư nhanh ngay trong giao diện Gmail.
  - Hiểu ngữ cảnh tiếng Việt tốt, có thể hỏi đáp và tìm kiếm thông tin rải rác trong hộp thư.
- **Hạn chế đối với bài toán học tập:**
  - Các tính năng đầy đủ gắn với gói Google Workspace hoặc Google AI đủ điều kiện (khả dụng tùy theo gói tài khoản trường học/doanh nghiệp/trả phí), chưa đồng đều với mọi tài khoản sinh viên.
  - Hoạt động khép kín trong hệ sinh thái Google: không đóng vai trò **cổng chặn bảo mật (`fail-closed`)** để kiểm soát việc chuyển tiếp tệp đính kèm sang **Module A (Hỏi đáp tài liệu)** hay dữ liệu nhiệm vụ sang **Module B (Trích xuất bài tập)**.
  - Nội dung email được xử lý trực tiếp trên dịch vụ đám mây của Google mà không có bước ẩn danh PII phía máy khách trước khi đưa vào mô hình.

### So sánh với Module D

| Tiêu chí | Bộ lọc Gmail | Gemini trong Gmail | Module D (Hệ thống của nhóm) |
|---|---|---|---|
| **Chi phí** | Miễn phí | Tùy gói Google Workspace / Google AI đủ điều kiện | Miễn phí phần lõi (chạy cục bộ không cần khóa); Gemini API / VirusTotal API tùy chọn theo hạn mức cấu hình |
| **Phân loại ngữ nghĩa học tập** | Thủ công theo luật tĩnh / từ khóa | Hỗ trợ tìm kiếm và tóm tắt hội thoại | Tự động gán nhãn (`assignment`, `announcement`, `schedule`, `phishing`, `spam`, `other`) |
| **Cơ chế cổng chặn bảo mật** | Lọc spam/phishing theo hộp thư chung | Trợ lý đọc/viết, không phải cổng chặn tệp sang hệ thống khác | **Fail-closed**: quét URL/HTML/tên hiển thị/tệp đính kèm + tra VirusTotal cho mục `SUSPICIOUS`; chặn tuyệt đối `MALICIOUS` |
| **Bảo vệ quyền riêng tư** | Theo chính sách xử lý của Google | Gửi trực tiếp nội dung trong hộp thư lên đám mây | Ẩn danh PII (email, SĐT, MSSV) trước khi gọi LLM; bọc thẻ `<email>` chống prompt injection; LLM không thể hạ `SafetyStatus` |
| **Tích hợp luồng học tập** | Độc lập trong hộp thư | Độc lập trong hệ sinh thái Google Workspace | Bàn giao trực tiếp `ClassifiedEmail` sang Module B (trích hạn nộp) và `SafeAttachment` kèm SHA-256 sang Module A (hỏi đáp tài liệu) |

**Kết luận:** Gmail và Gemini trong Gmail mạnh ở khả năng lọc spam quy mô lớn và hỗ trợ thao tác trực tiếp trong hộp thư cá nhân. Điểm khác biệt của Module D là **tính minh bạch khi giải thích rủi ro** (ghi nhận lý do URL/tệp, defang URL, kiểm tra SHA-256) và vai trò **cổng kiểm soát `fail-closed` đầu vào** bảo vệ cho toàn bộ chuỗi xử lý học tập phía sau (`D → B → C` và `D → A`).