# AI-D001 — Phân tích chức năng, lập kế hoạch và dựng khung pipeline Module D (WP-00, WP-01)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | AI-D001 |
| **Người thực hiện** | Hoàng Minh |
| **Thời gian** | 2026-11-08 đến 2026-11-09 |
| **Công cụ AI** | Google Antigravity (Claude Sonnet 4.6 Thinking), Claude Web (Claude 3.5 Sonnet) |
| **Mục đích** | Bóc tách kế hoạch nhóm để lập đặc tả `review_module_d.md`, xây dựng kế hoạch triển khai chi tiết `plan_module_d.md` (14 Work Packages), và triển khai mã nguồn giai đoạn 1 cho Module D: WP-00 (Khung sườn & Stub pipeline) và WP-01 (Đọc/parse file `.eml`). |
| **Prompt đầy đủ** | Xem nguyên văn từng lượt trong mục "Chi tiết nguyên văn theo lượt" bên dưới. |
| **Phản hồi đầy đủ** | Xem tóm tắt đối chiếu theo lượt và chi tiết kết quả bên dưới (`review_module_d.md`, `plan_module_d.md`, 14 file mã nguồn/test của WP-00 và WP-01). |
| **Nhận xét, đánh giá** | - **Lượt 1 (Review):** AI cấu trúc hóa tài liệu chi tiết, nhận diện đúng nguyên tắc "Chặn tại cổng" và khớp các trường Dataclass chung; tuy nhiên ban đầu đề xuất gọi VirusTotal cho mọi URL nên dễ cạn hạn mức miễn phí (4 request/phút).<br>- **Lượt 2 (Kế hoạch):** Kế hoạch kỹ thuật chặt chẽ, xử lý tốt nguy cơ Prompt Injection, lộ dữ liệu và hạn mức VirusTotal; tuy nhiên ước tính ban đầu 48h hơi vượt mốc 45h được giao.<br>- **Lượt 3 (Code WP-00, WP-01):** Khung mã nguồn tuân thủ nguyên tắc "Chặn tại cổng", không sửa `core/contracts.py`, bộ test fixture phong phú (tiếng Việt UTF-8, multipart, defang link). Khi chuẩn bị cài phụ thuộc thì gặp giới hạn quota, nhưng 14 file mã nguồn đã sinh hoàn chỉnh trước đó. |
| **Nội dung được sử dụng** | - Toàn bộ cấu trúc 9 đầu việc, đặc tả Dataclass và thiết kế pipeline băm SHA-256 trong `review_module_d.md`.<br>- Toàn bộ kiến trúc Work Packages, các quyết định kỹ thuật A1–A18, quy tắc an toàn và quy chuẩn test offline trong `plan_module_d.md`.<br>- Toàn bộ 14 file mã nguồn và kiểm thử cho `modules/email_security/` và `tests/email_security/` (WP-00, WP-01). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | - **Lượt 1:** Thắt chặt luồng quét URL — ưu tiên bộ lọc Heuristic cục bộ trước, chỉ gửi VirusTotal khi có nghi ngờ; giữ Gmail API ở mức tùy chọn mở rộng để ưu tiên xong `.eml` kịp mốc nối luồng tuần 3.<br>- **Lượt 2:** Cân đối lại thời lượng về đúng 45 giờ (hạ WP-03 xuống prototype -1h, chia sẻ WP-13 khảo sát SP1 với nhóm -2h).<br>- **Lượt 3:** Bỏ các đoạn import thừa; tinh chỉnh hàm `clean_filename` trong `parser.py` chỉ giữ chữ, số, `-`, `_` để tránh path traversal; bổ sung fallback giải mã UTF-8 với `errors="replace"` trong `parser.py` cho email lỗi charset/cp1258. |
| **Cách kiểm chứng** | - Đối chiếu từng đầu việc, số giờ và ràng buộc cứng C1–C7 với slide/kế hoạch của nhóm trưởng Long và `core/contracts.py`.<br>- Kiểm tra tài liệu VirusTotal API v3 (rate limit 4 req/phút, tra SHA-256) và Scikit-learn.<br>- Chạy `pytest tests/email_security/ -v` offline hoàn toàn: 70 test pass trong 0.35s; đối chiếu chữ ký `process_email` và `ClassifiedEmail` với `core/contracts.py`. |
| **Kết quả áp dụng** | Tạo `review_module_d.md`, `plan_module_d.md` và hoàn thành WP-00, WP-01 trong `modules/email_security/` cùng `tests/email_security/test_pipeline_stub.py` sẵn sàng merge nhánh chính. |

---

## Hội thoại (đánh số đối chiếu theo lượt)

### Lượt 1 — Phân tích yêu cầu & lập `review_module_d.md` (08/11/2026, 15:28)

**Prompt 1:**
```text
Dưới đây là kế hoạch chi tiết của dự án bài tập lớn môn Trí tuệ nhân tạo (Hệ thống Trợ lý AI học tập và lịch trình):

1. Bối cảnh & Luồng hệ thống: Gom email, đề bài và giáo trình thành lịch học có nhắc nhở, kèm hỏi đáp có trích dẫn trang. Gồm 4 module: D (Hoàng Minh - Email & Bảo mật), B (Trường - Trích xuất yêu cầu), A (Nam - Đọc tài liệu & Hỏi đáp), C (Long - Lập lịch & Nhắc nhở).

2. Chi tiết phân công của Module D (Hoàng Minh - 45 giờ): Nhập email từ file .eml (Gmail API ở chế độ thử nghiệm nếu kịp); Gán nhãn dữ liệu: email thật đã ẩn danh + bộ dữ liệu spam/phishing công khai; Phân loại email: so sánh TF-IDF + hồi quy logistic với LLM zero-shot (đo bằng Macro-F1); Tóm tắt email học tập bằng LLM; Phân tích URL: đặc trưng heuristic + VirusTotal API khi nghi ngờ; Băm file đính kèm (SHA-256), tra VirusTotal, chặn trước khi chuyển cho A và B; Đánh giá phân loại và phát hiện lừa đảo (Precision, recall); Giao diện hộp thư Streamlit có nhãn, tóm tắt, cảnh báo; Việc chung: hướng dẫn cài đặt và sử dụng (README), requirements.txt, quản lý khóa API; Đề bài: Khảo sát giải pháp hiện có (bộ lọc Gmail, Gemini trong Gmail) cho SP1, viết phần báo cáo SP2, ghi nhật ký AI SP3.

3. Giao diện dữ liệu chuẩn (Dataclass): D -> B: ClassifiedEmail(id, nhan, noi_dung, tom_tat, tep_dinh_kem, trang_thai_an_toan); D -> A: Tệp đính kèm an toàn (đường dẫn file, mã băm, email gốc).

4. Quy tắc: "Chặn tại cổng" - Nội dung có trạng thái độc không bao giờ được chuyển sang B hoặc A.

YÊU CẦU: Tôi là Hoàng Minh (phụ trách Module D). Hãy phân tích toàn bộ thông tin trên và tạo cho tôi 1 file review chi tiết đầy đủ chức năng của Module D (đặt tên là review_module_d.md) dưới định dạng Markdown, phân tích rõ ràng kiến trúc, các task cần làm, dataclass và rủi ro kỹ thuật để tôi mang sang Claude lập file plan.md.
```

**Phản hồi 1 (tóm tắt nội dung chính lưu tại `docs/review_module_d.md`):**
1. Phân tích vai trò cổng vào của Module D và nguyên tắc bất biến "Chặn tại cổng".
2. Sơ đồ luồng dữ liệu chi tiết giữa Module D với Module B và Module A.
3. Khai báo mã nguồn mẫu các Python Dataclass (`ClassifiedEmail`, `SafeAttachment`).
4. Danh mục chi tiết 9 đầu việc tương ứng 45 giờ theo kế hoạch 5 tuần.
5. Thiết kế kỹ thuật: pipeline TF-IDF + LogisticRegression vs LLM Zero-shot; cơ chế Heuristic + tra cứu mã hash SHA-256 qua VirusTotal API kết hợp local cache.
6. Phác thảo giao diện Streamlit màn hình Hộp thư (Inbox).
7. Đánh giá 6 rủi ro kỹ thuật (Rate limit VirusTotal, lộ dữ liệu cá nhân, LLM hallucination, encoding tiếng Việt...) kèm phương án xử lý.
8. Thiết lập các chỉ số định lượng: Macro-F1 phân loại >= 0.80, Precision phát hiện phishing >= 0.90.

---

### Lượt 2 — Thiết kế kiến trúc & lập `plan_module_d.md` (08/11/2026, 16:15)

**Prompt 2:**
```text
Dưới đây là nội dung file review chức năng Module D (review_module_d.md) vừa được tạo từ tài liệu đặc tả của nhóm: [Đính kèm toàn bộ review_module_d.md]. Bạn hãy đóng vai trò là Senior AI Engineer, đánh giá, định hướng kỹ thuật và soạn giúp tôi một file kế hoạch chi tiết plan.md cho Module D (chia thành các task nhỏ từ cấu hình môi trường, xử lý file .eml, mô hình TF-IDF vs Zero-shot, quét SHA-256 VirusTotal, đến giao diện Streamlit và kiểm thử). Mỗi task nêu rõ: mục tiêu, thư viện cần dùng, luồng xử lý và cấu trúc file code để tôi đưa vào AI coding assistant giải quyết từng bước.
```

**Phản hồi 2 (tóm tắt nội dung chính lưu tại `docs/plan_module_d.md`):**
1. Điều chỉnh 18 quyết định thiết kế (A1 đến A18): quét an toàn trước khi gọi LLM, kiểm tra magic bytes, SQLite cache cho VirusTotal, `FeatureUnion` cho tiếng Việt.
2. Kiến trúc thư mục chuẩn và pipeline 10 bước nghiêm ngặt tuân thủ nguyên tắc "Chặn tại cổng".
3. Khai báo các mô hình dữ liệu nội bộ (`Reason`, `Reputation`, `UrlFinding`, `AttachmentFinding`, `ProcessedEmail`).
4. Chia chi tiết 14 Work Packages (WP-00 đến WP-13) theo thứ tự lát cắt dọc với tổng thời lượng 48h (cân đối về 45h).
5. Chiến lược test cấm gọi mạng (offline test) và checklist Definition of Done.

---

### Lượt 3 — Triển khai khung sườn & bộ đọc `.eml` WP-00, WP-01 (09/11/2026, 13:20)

**Prompt 3:**
```text
Dựa trên @docs/plan_module_d.md và hợp đồng @core/contracts.py, hãy thực hiện ngay 2 gói việc ban đầu: WP-00 (Khung sườn & Stub pipeline) và WP-01 (Đọc file .eml):

1. modules/email_security/models.py: Giữ nguyên Enum SafetyStatus, EmailLabel từ core/contracts.py; tạo dataclass nội bộ: Reason, Reputation, UrlFinding, AttachmentFinding, ProcessedEmail.
2. modules/email_security/config.py: Settings nạp từ .env (whitelist, max_mb, VT key, LLM provider).
3. modules/email_security/safety.py: hàm aggregate_safety, can_forward.
4. modules/email_security/urls.py: trích xuất URL và defang URL (http -> hxxp).
5. modules/email_security/parser.py: dùng email stdlib (policy=default) đọc .eml, trích xuất headers, body text (plain/html), url, tệp đính kèm băm SHA-256.
6. modules/email_security/pipeline.py: process_email stub nhận .eml, trả về ProcessedEmail bọc ClassifiedEmail và SafeAttachment chuẩn contracts.
7. modules/email_security/__init__.py: export public API.
8. tests/email_security/test_pipeline_stub.py: viết bộ test pytest offline 100% không cần mạng và API key.

Yêu cầu: Code sạch, type-hint Python 3.11, tuyệt đối không sửa core/contracts.py.
```

**Phản hồi 3 (tóm tắt kết quả thực thi — 14 tệp tin):**
1. **Khung sườn logic nội bộ (`modules/email_security/`):**
   - `models.py`: Khai báo `Reason`, `Reputation`, `UrlFinding`, `AttachmentFinding`, `ProcessedEmail` làm tầng bao bọc an toàn quanh `ClassifiedEmail`.
   - `config.py`: Khởi tạo lớp `Settings` nạp tham số cấu hình từ `.env`.
   - `safety.py`: Hàm `aggregate_safety` tổng hợp mức nghiêm trọng tối đa và `can_forward` chặn email độc hại.
   - `urls.py`: Regex trích xuất link và hàm `defang_url` biến đổi link an toàn khi hiển thị.
   - `parser.py`: Bộ phân giải RFC 822 chuẩn hóa tiếng Việt và tính SHA-256 cho tệp đính kèm.
   - `pipeline.py`: Hàm điều phối chính `process_email` (stub) và `approve_suspicious`.
   - `__init__.py`: Xuất khẩu giao diện công khai cho Module B và app Streamlit.
2. **Môi trường & dữ liệu kiểm thử (`tests/email_security/`):**
   - `conftest.py`: Fixture ngắt kết nối mạng giả lập.
   - 4 fixture email mẫu: `plain_text.eml`, `vietnamese_utf8.eml`, `phishing_html.eml`, `multipart_attach.eml`.
   - `test_pipeline_stub.py`: Hơn 600 dòng kiểm thử đơn vị và tích hợp stub chạy độc lập.
