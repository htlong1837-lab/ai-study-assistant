# AI-D002 — Phân loại email, ẩn danh PII, tóm tắt, quét URL/tệp đính kèm và VirusTotal (WP-02 đến WP-08)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | AI-D002 |
| **Người thực hiện** | Hoàng Minh |
| **Thời gian** | 2026-11-11 đến 2026-11-16 |
| **Công cụ AI** | Google Antigravity (VS Code Extension), Gemini |
| **Mục đích** | Triển khai đầy đủ các bộ phân loại và quét an toàn cho Module D: WP-02a/02b/03/04 (dataset mẫu, TF-IDF + Logistic Regression, LLM Zero-shot, đối sánh Macro-F1), WP-05 (ẩn danh PII & tóm tắt LLM), WP-06 (quét URL heuristic offline), WP-08 (quét tệp đính kèm bằng SHA-256, phần mở rộng, magic bytes, ZIP) và WP-07 (VirusTotal v3 API + cache SQLite + giới hạn tần suất). |
| **Prompt đầy đủ** | Xem nguyên văn từng lượt trong mục "Chi tiết nguyên văn theo lượt" bên dưới. |
| **Phản hồi đầy đủ** | Xem tóm tắt đối chiếu theo lượt và chi tiết kết quả bên dưới. |
| **Nhận xét, đánh giá** | - **Lượt 1 (WP-02..04):** Cấu trúc pipeline Scikit-learn chuẩn với `FeatureUnion` bắt tốt tiếng Việt; prompt LLM có bọc thẻ XML `<email>` chống injection. Hạn chế: bộ dữ liệu ban đầu 40 mẫu hơi nhỏ, cần mở rộng thêm.<br>- **Lượt 2 (WP-05, WP-06):** Tuân thủ quy tắc "Chặn tại cổng" (không gửi email độc sang LLM), che đủ email/SĐT/MSSV trước khi tóm tắt và có bộ luật heuristic phát hiện domain mạo danh trường học; danh sách trường/rút gọn cần cập nhật mở rộng thêm.<br>- **Lượt 3 (WP-07, WP-08):** Mã nguồn sạch, bám sát `SafeAttachment` và `SafetyStatus` trong `core/contracts.py`. Dùng hoàn toàn thư viện chuẩn Python (`hashlib`, `zipfile`, `sqlite3`, `urllib.request`) nên không phát sinh thư viện ngoài và giữ app gọn nhẹ. |
| **Nội dung được sử dụng** | - Logic phân loại n-gram TF-IDF + Logistic Regression, hàm gọi LLM phân loại bọc XML và script 5-fold CV.<br>- Toàn bộ logic regex ẩn danh PII, luồng chặn tóm tắt email độc, bộ luật quét URL heuristic và unit tests.<br>- Toàn bộ kiến trúc hàm băm SHA-256, bảng chữ ký magic bytes (`MZ`, `ELF`, `Mach-O`), kiểm tra tệp ZIP, cấu trúc bảng cache `vt_cache` trên SQLite và luồng chỉ tra VirusTotal khi kết quả tĩnh là `SUSPICIOUS`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | - **Lượt 1:** Tự sửa hàm fallback trong `llm_zeroshot.py` để bắt thêm `TimeoutError` và bổ sung mock cho bài test pass 100% khi ngắt mạng.<br>- **Lượt 2:** Đối chiếu kiểu trả về `UrlFinding` và `Reason` khớp `modules/email_security/models.py`; bổ sung kịch bản fallback offline khi LLM lỗi kết nối.<br>- **Lượt 3:** Rà soát tham số mặc định (`DEFAULT_VT_DB_PATH = Path("data/vt_cache.sqlite")`) để đảm bảo thư mục `data/` không đẩy cache thật lên Git (đã có trong `.gitignore`); bổ sung hàm `verify_url_with_vt()` nối `url_scanner.py` sang `VirusTotalClient.lookup_url()`. |
| **Cách kiểm chứng** | - Chạy `python -m modules.email_security.classifier.compare` kiểm tra bảng F1 và `pytest tests/email_security/test_classifier.py -v` offline.<br>- Chạy `pytest tests/email_security/ -v` (gồm `test_redact_summarizer.py`, `test_url_scanner.py`, `test_attachment_scanner.py`, `test_virustotal.py`) với các ca giả lập (PDF hợp lệ, `.exe` đổi đuôi `.pdf` giữ header `MZ`, ZIP chứa `.bat`, mock API VirusTotal bằng `unittest.mock.patch`, SQLite `:memory:`).<br>- Chạy `ruff check .` và `ruff format --check .` đạt chuẩn CI nhóm. |
| **Kết quả áp dụng** | Hoàn thiện toàn bộ lõi xử lý WP-02 đến WP-08 trong `modules/email_security/` (`classifier/`, `redact.py`, `summarizer.py`, `url_scanner.py`, `attachment_scanner.py`, `virustotal.py`), dữ liệu `data/emails_labeled.jsonl` và các bộ test tương ứng. |

---

## Hội thoại (đánh số đối chiếu theo lượt)

### Lượt 1 — Bộ phân loại email WP-02a, WP-02b, WP-03, WP-04 (11/11/2026, 10:15)

**Prompt 1:**
```text
Hỗ trợ viết phần WP-02a, 02b, 03, 04 cho Module D: đầu tiên là tự tạo bộ data mẫu emails_labeled.jsonl (tối thiểu 40 mail tiếng Việt chia đủ 4 nhãn coursework, announcement, phishing, other); tiếp theo code tfidf_lr.py (WP-02b) làm BaselineClassifier xài FeatureUnion gộp word n-gram (1,2) vs char_wb (2,4) qua TfidfVectorizer rồi đẩy vào LogisticRegression(class_weight='balanced', max_iter=200), viết hàm train từ file vs predict trả về (EmailLabel, confidence); xong sang llm_zeroshot.py (WP-03) làm LLMZeroShotClassifier xài LLMClient, nhớ bọc mail vô thẻ <email>...</email> để chống Prompt Injection, API lỗi hay mất mạng thì auto fallback về EmailLabel.OTHER; kế tiếp code compare.py (WP-04) chạy 5-fold Cross Validation in classification_report (Precision, Recall, Macro-F1) cho Baseline + đo tốc độ inference mẫu của LLM rồi xuất thẳng ra file docs/email_classifier_comparison.md lấy số liệu làm báo cáo SP2; cuối cùng viết full pytest trong test_classifier.py (dùng mock LLMClient chạy offline 100%). Nhớ code sạch, full type hint Python 3.11+, bám sát core/contracts.py vs tuyệt đối ko dùng thư viện ngoài requirements.txt là ok
```

**Phản hồi 1:**
Sinh các file mã nguồn: `data/emails_labeled.jsonl`, `modules/email_security/classifier/tfidf_lr.py`, `modules/email_security/classifier/llm_zeroshot.py`, `modules/email_security/classifier/compare.py`, `tests/email_security/test_classifier.py` và tài liệu đối sánh `docs/email_classifier_comparison.md`.
- *Thông tin mô hình:* Baseline là `sklearn.linear_model.LogisticRegression` trên TF-IDF word/char `FeatureUnion`. Bộ phân loại zero-shot là `LLMZeroShotClassifier` qua `core.llm_client`; provider/model lấy từ `LLM_PROVIDER`/`LLM_MODEL` (cấu hình mặc định lúc kiểm tra sau này là `gemini-2.5-flash`; nhật ký gốc không lưu giá trị provider/model đã dùng trong lần chạy ngày 11/11).

---

### Lượt 2 — Ẩn danh PII, Tóm tắt & Quét URL offline WP-05, WP-06 (14/11/2026, 19:45)

**Prompt 2:**
```text
Hỗ trợ viết phần WP-05 vs WP-06 cho Module D (ai-study-assistant), gồm 4 đầu việc chính: viết redact.py dùng regex che sạch PII (email, sđt VN, MSSV); viết summarizer.py tóm tắt mail học tập (tối đa 150 ký tự) nhưng nhớ "chặn tại cổng" — mail độc hại là block cứng ko gọi LLM, mail ko pải học tập thì trả rỗng, trước khi đẩy lên LLM phải che PII trc vs có fallback offline (cắt 2 câu đầu) phòng khi mất mạng/API toang; viết url_scanner.py quét link offline bằng heuristic để bắt mấy link trỏ thẳng IP hay link rút gọn (SUSPICIOUS) vs link fake trường ĐH VN/lừa đảo (MALICIOUS); cuối cùng là viết full unit test chạy offline 100% (dùng mock LLM) để check hết đống trên. Chú ý đọc kỹ contracts.py, models.py, urls.py cho khớp 100% kiểu dữ liệu, tuyệt đối cấm đụng vào contracts.py, xong xuôi thì chạy pytest bao h pass xanh lè hết là ok
```

**Phản hồi 2:**
Sinh mã nguồn cho `modules/email_security/redact.py`, `modules/email_security/summarizer.py`, `modules/email_security/url_scanner.py` cùng 2 bộ kiểm thử `tests/email_security/test_redact_summarizer.py` và `tests/email_security/test_url_scanner.py`.

---

### Lượt 3 — Quét tệp đính kèm & VirusTotal v3 API WP-08, WP-07 (16/11/2026)

**Prompt 3:**
```text
Hỗ trợ viết phần WP-08 vs WP-07 cho Module D: đầu tiên là code attachment_scanner.py (WP-08) để quét tĩnh file đính kèm — tính mã băm SHA-256 chuẩn 64 ký tự hex, block cứng (MALICIOUS) mấy file đuôi nguy hiểm/đuôi kép kiểu .pdf.exe hay check Magic Bytes lòi ra MZ/ELF/Mach-O, check .pdf mất header %PDF- (SUSPICIOUS), soi ruột file .zip xem có giấu file thực thi (MALICIOUS) hay đặt pass (SUSPICIOUS) ko, nhớ luật "chặn tại cổng" chỉ tạo SafeAttachment gửi Module A khi SAFE (hoặc SUSPICIOUS nếu bật cờ), còn MALICIOUS thì auto None; tiếp theo là code virustotal.py (WP-07) tích hợp VirusTotal v3 API bằng thư viện chuẩn/có sẵn (đọc VIRUSTOTAL_API_KEY, thiếu key thì fallback về heuristic ko crash), kèm cache SQLite (vt_cache.sqlite, TTL 24h) vs rate limit 4 req/phút, nguyên tắc vàng là heuristic chạy trc, chỉ gọi VT check URL/hash khi kết quả đang SUSPICIOUS (trừ khi bật force_vt=True) rồi quy đổi số engine báo lỗi ra MALICIOUS/SUSPICIOUS/SAFE; cuối cùng viết full unit test cho cả 2 file (dùng mock API vs SQLite :memory:), chạy pytest + ruff check . bao h pass xanh 100% toàn repo là ok
```

**Phản hồi 3:**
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
