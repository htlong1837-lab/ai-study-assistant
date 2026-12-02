# Nhật ký sử dụng AI — AI-D006

| Trường thông tin | Nội dung |
| :--- | :--- |
| **Mã tương tác** | AI-D006 |
| **Thời gian** | 16/11/2026 |
| **Thành viên thực hiện** | Hoàng Minh (Module D – Email & Bảo mật) |
| **Công cụ AI** | Gemini |
| **Mục đích** | Thiết kế, sinh mã nguồn triển khai và kiểm thử cho WP-08 (quét tệp đính kèm bằng SHA-256, phần mở rộng, magic bytes, kiểm tra nội dung ZIP) và WP-07 (tích hợp VirusTotal v3 API kèm bộ nhớ đệm SQLite và giới hạn tốc độ gọi API). |

---

## 1. Nội dung tương tác (Prompt & Phản hồi)

### Prompt đầy đủ
> `Hỗ trợ viết phần WP-08 vs WP-07 cho Module D: đầu tiên là code attachment_scanner.py (WP-08) để quét tĩnh file đính kèm — tính mã băm SHA-256 chuẩn 64 ký tự hex, block cứng (MALICIOUS) mấy file đuôi nguy hiểm/đuôi kép kiểu .pdf.exe hay check Magic Bytes lòi ra MZ/ELF/Mach-O, check .pdf mất header %PDF- (SUSPICIOUS), soi ruột file .zip xem có giấu file thực thi (MALICIOUS) hay đặt pass (SUSPICIOUS) ko, nhớ luật "chặn tại cổng" chỉ tạo SafeAttachment gửi Module A khi SAFE (hoặc SUSPICIOUS nếu bật cờ), còn MALICIOUS thì auto None; tiếp theo là code virustotal.py (WP-07) tích hợp VirusTotal v3 API bằng thư viện chuẩn/có sẵn (đọc VIRUSTOTAL_API_KEY, thiếu key thì fallback về heuristic ko crash), kèm cache SQLite (vt_cache.sqlite, TTL 24h) vs rate limit 4 req/phút, nguyên tắc vàng là heuristic chạy trc, chỉ gọi VT check URL/hash khi kết quả đang SUSPICIOUS (trừ khi bật force_vt=True) rồi quy đổi số engine báo lỗi ra MALICIOUS/SUSPICIOUS/SAFE; cuối cùng viết full unit test cho cả 2 file (dùng mock API vs SQLite :memory:), chạy pytest + ruff check . bao h pass xanh 100% toàn repo là ok`

### Phản hồi đầy đủ từ AI
AI đã đề xuất mã nguồn Python hoàn chỉnh cho hai mô-đun:
1. **`modules/email_security/attachment_scanner.py` (WP-08):**
   - Hàm `compute_sha256()` tính mã băm SHA-256 (64 ký tự hex chữ thường) khớp chuẩn kiểm tra định dạng của `SafeAttachment` trong `core/contracts.py`.
   - Bộ lọc tĩnh kiểm tra phần mở rộng nguy hiểm (`DANGEROUS_EXTENSIONS` gồm `.exe`, `.bat`, `.ps1`, `.vbs`, `.js`, `.jar`, `.dll`... bao gồm cả phần mở rộng kép như `baitap.pdf.exe`).
   - Bộ kiểm tra Magic Bytes đầu tệp (`EXECUTABLE_MAGIC_SIGNATURES` nhận diện `MZ` của Windows PE, `\x7fELF` của Linux và Mach-O của macOS) để phát hiện tệp thực thi giả mạo tài liệu `.pdf`/`.docx`/`.xlsx`, đồng thời kiểm tra chữ ký chuẩn `%PDF-` cho tệp `.pdf`.
   - Hàm `_inspect_zip()` dùng thư viện chuẩn `zipfile` để rà soát tệp thực thi ẩn bên trong file nén `.zip` hoặc cảnh báo file nén đặt mật khẩu.
   - Thực thi quy tắc **Chặn tại cổng**: chỉ trả về đối tượng `SafeAttachment` khi trạng thái là `SAFE` (hoặc `SUSPICIOUS` nếu bật cờ `allow_suspicious=True`), tuyệt đối trả về `None` nếu `MALICIOUS`.
2. **`modules/email_security/virustotal.py` (WP-07):**
   - Lớp `VirusTotalClient` đọc `VIRUSTOTAL_API_KEY` từ biến môi trường, sử dụng thư viện chuẩn `urllib.request`, `sqlite3`, `base64`, `time`.
   - Lưu bộ nhớ đệm (cache) vào cơ sở dữ liệu SQLite (`data/vt_cache.sqlite`) theo cặp khóa `(resource_type, resource_key)` (`url` hoặc `sha256`) kèm thời gian sống (TTL mặc định 24 giờ) để tránh gọi trùng lặp.
   - Cơ chế giới hạn tần suất gọi API (`min_interval_seconds = 15.0`, tương đương tối đa 4 lượt/phút theo hạn mức gói miễn phí của VirusTotal).
   - Hàm `verify_attachment_with_vt()` thực hiện nguyên tắc *heuristic chạy trước, chỉ tra VirusTotal khi ở trạng thái `SUSPICIOUS`*, tự động fallback an toàn nếu chưa cấu hình API key hoặc gặp lỗi mạng/HTTP.

---

## 2. Nhận xét, đánh giá và kiểm chứng

| Hạng mục | Chi tiết |
| :--- | :--- |
| **Nhận xét, đánh giá** | Mã nguồn AI sinh ra sạch, bám sát hợp đồng dữ liệu `SafeAttachment` và `SafetyStatus` trong `core/contracts.py`. Việc dùng hoàn toàn thư viện chuẩn của Python (`hashlib`, `zipfile`, `sqlite3`, `urllib.request`) giúp không phát sinh thêm thư viện ngoài trong `requirements.txt` và giữ ứng dụng gọn nhẹ. |
| **Nội dung được sử dụng** | Giữ lại toàn bộ kiến trúc hàm băm SHA-256, bảng chữ ký magic bytes (`MZ`, `ELF`, `Mach-O`), logic kiểm tra tệp ZIP, cấu trúc bảng cache `vt_cache` trên SQLite và luồng chỉ tra cứu VirusTotal khi kết quả tĩnh là `SUSPICIOUS`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | - Kiểm tra và rà soát lại các tham số mặc định (đường dẫn `DEFAULT_VT_DB_PATH = Path("data/vt_cache.sqlite")`) để đảm bảo thư mục `data/` không đẩy dữ liệu cache thật lên Git (đã có trong `.gitignore`).<br>- Bổ sung thêm hàm kết hợp `verify_url_with_vt()` (nối kết quả từ `url_scanner.py` của WP-06 sang `VirusTotalClient.lookup_url()`) để hoàn thiện luồng quét liên kết. |
| **Cách kiểm chứng** | - Chạy bộ kiểm thử đơn vị (`pytest tests/email_security/test_attachment_scanner.py tests/email_security/test_virustotal.py`) với các kịch bản giả lập (tệp PDF hợp lệ, tệp `.exe` đổi đuôi thành `.pdf` nhưng giữ header `MZ`, tệp ZIP chứa `.bat`, giả lập phản hồi API VirusTotal bằng `unittest.mock.patch`, kiểm tra cache hit/miss trên SQLite `:memory:`).<br>- Chạy công cụ kiểm tra định dạng và lỗi tĩnh `ruff check .` và `ruff format --check .` để đảm bảo đạt chuẩn CI của nhóm. |
| **Kết quả áp dụng** | Đã tích hợp vào `modules/email_security/attachment_scanner.py` và `modules/email_security/virustotal.py`, sẵn sàng nối vào luồng xử lý tổng của Module D và giao diện `views/email_security.py`. |