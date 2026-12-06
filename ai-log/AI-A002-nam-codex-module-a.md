# AI-A002 — Nhật ký thực thi và chỉnh sửa Module A

| Trường thông tin | Nội dung |
|---|---|
| Mã tương tác | AI-A002 |
| Người thực hiện | Nam |
| Thời gian | 2026-11-09 đến 2026-12-05; cập nhật nhật ký ngày 2026-12-06 |
| Công cụ AI | Codex (GPT-6), làm việc trong repo qua VS Code |
| Mục đích | Hoàn thiện luồng tài liệu của Module A theo yêu cầu chỉ nhận file qua Module D; sửa import PyMuPDF; chuẩn hóa và chạy bộ benchmark Q&A với PDF giáo trình; ghi nhận chính xác lỗi Q8. |
| Prompt đầy đủ | Các yêu cầu nguyên văn được ghi ở mục “Yêu cầu và trao đổi”. Phần này chỉ gồm công việc thực thi code và xử lý benchmark. |
| Phản hồi đầy đủ | Diễn biến thực thi, file thay đổi, cách kiểm tra và kết quả được ghi chi tiết ở các mục dưới. |
| Nhận xét, đánh giá | Codex đã lần theo luồng D→A, mô tả việc xác minh SHA-256 và phân biệt lỗi citation của Q8 với lỗi dữ liệu. Codex cũng ghi rõ những giới hạn của benchmark, như gold answer chưa được xác nhận thủ công. Codex bị vướng một vấn đề là làm phình code, phải sửa rất nhiều khi thực thi sửa module |
| Nội dung được sử dụng | Luồng D→A qua `SafeAttachment`; xác minh SHA-256 trước khi parse; thay import `fitz` thành `pymupdf`; dataset 30 câu và kết quả Gemini; phần cập nhật báo cáo benchmark. |
| Nội dung chỉnh sửa hoặc loại bỏ | Bỏ chức năng tải PDF/TXT/Markdown trực tiếp trong views/qa.py; thay bằng luồng nhận SafeAttachment từ Module D. Thêm load_safe_attachment trong modules/qa/loader.py để kiểm tra file tồn tại, không rỗng và SHA-256 khớp trước khi parse. Sửa views/email_security.py để chuyển các file đính kèm an toàn sang A, tránh thêm trùng. Đổi import fitz thành import pymupdf as fitz trong parser và fixture kiểm thử.  

Với benchmark, chuẩn hóa định dạng gold_evidence thành chuỗi theo yêu cầu của runner. Cập nhật báo cáo để ghi Q8 là lỗi citation verifier. Không sửa đáp án/bằng chứng Q8 hoặc nới verifier để ép câu này thành pass. Phần nội dung câu hỏi, đáp án chuẩn, cờ review và chỉnh sửa Q24 do người dùng cung cấp hoặc cập nhật; Codex hỗ trợ kiểm tra và hướng dẫn. |
| Cách kiểm chứng | Validator kiểm tra dataset và bằng chứng trên PDF; test QA mục tiêu; Ruff; đối chiếu file kết quả của runner và lỗi Q8. |
| Kết quả áp dụng | A chỉ nhận tài liệu được Module D chuyển sang; bộ benchmark có 30 bản ghi; lần chạy `gemini-3.5-flash-lite` có 29 câu được đánh giá và Q8 bị citation verifier từ chối. Gold answers vẫn cần người xác nhận nội dung. |

## 1. Yêu cầu và trao đổi

### Bốn phiên Codex ngày 2026-11-09 (bổ sung từ nhật ký cũ)

1. **Sửa theo review PR**  
   **Prompt:** `ok tôi đã duyệt file bạn tạo là plan-fixes-from-review. Bây giờ thực thi sửa dựa trên file này nhé`  
   **Kết quả:** Chuyển QA sang `modules/qa/`, tích hợp `views/qa.py` vào app chung và dùng contract dùng chung; bỏ implementation trùng trong `src/`, SDK cũ, spec trùng và sáu script Specify. Kiểm tra ghi nhận `91 passed`; app khởi động được. Còn chờ Nam xác nhận fixture/key-like có từng là credential thật không.

2. **Xác nhận thu hồi key**  
   **Prompt:** `ok đã xóa rồi`  
   **Kết quả:** Ghi nhận theo xác nhận của Nam rằng key cũ đã được xóa/thu hồi; cập nhật tài liệu audit. Không truy cập tài khoản Google và không rewrite lịch sử Git.

3. **Fixture chưa xác định**  
   **Prompt:** `Fixture cũ trong test có hình thức giống API key; tôi không nhớ nó có trùng với key thật hay không. Giá trị được lược bỏ khỏi nhật ký.`  
   **Kết quả:** Đánh dấu fixture là chưa xác định; không kết luận thật/giả, không khôi phục key và không sửa lịch sử Git.

4. **Xác nhận fixture là giả**  
   **Prompt:** `nhưng mà tôi nhận ra là fixture này là giả nhé vì cấu trúc của nó là [chuỗi giả tuần tự đã lược bỏ], là giả nhé`  
   **Kết quả:** Ghi nhận fixture là chuỗi giả tuần tự theo xác nhận của Nam; đánh dấu A0 hoàn tất và cập nhật audit. Không ghi giá trị fixture/key vào nhật ký.


### Yêu cầu ban đầu

**Prompt:** “tôi làm phần A trong file, Nam (A) thì các vấn đề trong module A của tôi đã được liệt kê ra rồi, bạn hãy đọc dự án của tôi và sửa theo file nhé, chốt là file bắt buộc đi qua D”

**Phản hồi và việc thực thi:** Đối chiếu kế hoạch với cấu trúc repo; giữ ràng buộc tài liệu phải đi qua cổng D. Tập trung vào giao diện Q&A, loader, parser và điểm chuyển tiếp từ email security.

### Import PyMuPDF

**Prompt:** “phần Đổi `import fitz` thành `import pymupdf` đã hoàn thành rồi nhỉ?”

**Phản hồi và việc thực thi:** Đổi import trong `modules/qa/document_parser.py` và `tests/qa/conftest.py` sang `import pymupdf as fitz`, giữ alias nội bộ để không phải thay các lời gọi `fitz` hiện hữu.

### Chuẩn bị benchmark từ PDF giáo trình

**Các prompt:** Người dùng hỏi cách dùng `dataset.template.jsonl`, các trường cần điền, ví dụ một hàng thực tế, có thể tạo benchmark từ PDF thô không, và ý nghĩa ba loại `type`.

**Phản hồi và việc thực thi:** Giải thích trường câu hỏi/đáp án chuẩn/trang/bằng chứng và đoạn trích; phân biệt `whole_document`, `passage`, `unanswerable`; hướng dẫn tạo dữ liệu chuẩn từ PDF. Người dùng cung cấp và sửa `benchmarks/qa/dataset.jsonl`.

### Sửa schema và kiểm tra các bản ghi

**Prompt:** Người dùng hỏi kiểm tra dataset đã sửa, cờ `needs_human_review`, `review_notes`, cách sửa Q24 khi đoạn trích đi qua cuối/trang kế, và thông báo `DATASET ERROR: full benchmark has 1 record(s) pending human review`.

**Phản hồi và việc thực thi:** Kiểm tra schema benchmark; chuyển `gold_evidence` từ object sang chuỗi trích dẫn theo schema runner yêu cầu (24 bản ghi được chỉnh định dạng, giữ nguyên nội dung evidence). Dataset có 30 bản ghi, chia 12 `whole_document`, 12 `passage`, 6 `unanswerable`. Validator kiểm tra cấu trúc và sự hiện diện của evidence trong PDF, không chứng nhận đáp án chuẩn đúng về học thuật.

Q24 được giữ trên PDF trang 35 với `passage_text` nằm trọn trong một trang. Ghi chú review vẫn cảnh báo đáp án do AI nháp cần người rà soát; việc đặt `needs_human_review` thành `false` chỉ cho phép runner chạy, không thay thế xác nhận chất lượng gold answer.

### Chạy benchmark và xử lý lỗi model

**Prompt:** Người dùng hỏi cách chạy benchmark, API key lấy ở đâu, rồi gửi lần lượt lỗi từ Gemini.

**Phản hồi và việc thực thi:** Đọc ba file kết quả thực tế trong `benchmarks/qa/results/`:

| File kết quả | Model | Kết quả ghi trong file |
|---|---|---|
| `run-20261119T093253Z.json` | `gemini-2.5-flash` | 30 bản ghi lỗi `ClientError`; API trả 404 cho model không còn khả dụng với tài khoản/project đó. |
| `run-20261119T095529Z.json` | `gemini-3.8-flash` | 29 lỗi request; log API người dùng gửi báo quota free-tier 20 request/ngày đã hết. |
| `run-20261119T100552Z.json` | `gemini-3.5-flash-lite` | 29 câu có kết quả được đánh giá; `qa_08` lưu lỗi `ValueError`. |

Các lỗi model/quota được tách khỏi lỗi dữ liệu benchmark. Không ghi lần chạy 404 hoặc hết quota thành kết quả chất lượng của câu trả lời.

### Chẩn đoán Q8 và cập nhật số liệu

**Prompt:** Người dùng gửi lỗi `CITATION_NOT_FOUND` cho `qa_08`, hỏi cách xử lý Q8 và liệu benchmark đã hoàn thành chưa.

**Phản hồi và việc thực thi:** Đối chiếu câu Q8 “Tiền có những chức năng nào?” với gold answer và kết quả runner. Dataset có đủ năm chức năng tiền; lỗi xảy ra khi hai citation do Gemini sinh ra không được verifier tìm thấy trong ngữ cảnh đã gửi. Vì vậy đây là citation failure của câu trả lời, không phải lỗi cấu trúc dataset. Không sửa gold evidence hoặc nới verifier để biến câu này thành pass.

Cập nhật `docs/report/A-hoi-dap.md` để ghi: đã thử đủ 30 câu; 29 câu được đưa vào thống kê trả lời; Q8 bị từ chối do `CITATION_NOT_FOUND`. Báo cáo phân biệt citation có nguyên văn trong tài liệu với mức khớp gold evidence, và nêu rõ gold answers vẫn cần người rà soát. Chỉ số chính của lần chạy `gemini-3.5-flash-lite`: toàn tài liệu 11/12 được chấp nhận và 1 citation failure; passage 12/12; unanswerable 6/6 từ chối đúng. `exact match` là 0% theo so khớp chuẩn hóa; chi phí không được đo.

## 2. Chi tiết chỉnh sửa code

### `views/email_security.py`

Trong `do_forward(p)`, sau các kiểm tra hiện có về trạng thái độc hại/đáng ngờ và `p.can_forward`, thêm bước chuyển các `p.safe_attachments` sang `st.session_state["qa_safe_attachments"]`. Dùng `setdefault` và chỉ append nếu attachment chưa có để tránh thêm trùng. Tệp bị chặn không được đưa vào A.

### `modules/qa/loader.py`

Thêm `SafeAttachment` vào imports và bổ sung `load_safe_attachment(attachment, parse_timeout_seconds=...)`:

1. Chuyển `attachment.path` thành `Path`, yêu cầu file tồn tại.
2. Đọc bytes, từ chối file rỗng.
3. Tính SHA-256 và so với hash do D cung cấp; nếu khác thì báo lỗi vì file có thể đổi sau khi quét.
4. Tạo `doc_id` ổn định từ `email_id` và SHA-256.
5. Gọi `load_document_bytes` với tên file, bytes, `doc_id` và timeout parser hiện có.

### `views/qa.py`

Bỏ widget upload trực tiếp PDF/TXT/Markdown. Trang chỉ lọc và nhận đối tượng `SafeAttachment` từ khóa session state `qa_safe_attachments`, hiển thị danh sách file D đã duyệt và cho chọn một file. Khi file đổi, gọi `load_safe_attachment`, đọc PDF bytes cho reader và khởi tạo lại trạng thái tài liệu/thread/event/cache. Hash được kiểm tra lại trước khi lưu bytes vào session. Khi không có attachment hợp lệ, xóa document/hash/PDF/thread/cache cũ để tài liệu từ phiên trước không lọt vào reader.

### `modules/qa/document_parser.py` và `tests/qa/conftest.py`

Dùng `import pymupdf as fitz` thay cho `import fitz`; giữ cách gọi API nội bộ hiện có qua alias `fitz`.

### Tài liệu trạng thái Module A

`docs/module-a/decisions.md` ghi quyết định A chỉ nhận `SafeAttachment` từ D, xác minh hash và không mở upload trực tiếp. `docs/module-a/status.md` cập nhật Phase 5.2: luồng D→A đã có trong code nhưng browser/end-to-end với các module vẫn cần xác minh riêng.

## 3. Kiểm tra đã thực hiện

- Validator benchmark: xác nhận 30 dòng đúng schema; evidence được kiểm tra có trong trang PDF tương ứng. Việc này không xác nhận gold answer đúng.
- Test mục tiêu QA: `tests/test_qa_app.py` và `tests/test_qa_loader.py` — 11 passed.
- Ruff trên các file code A đã sửa — pass.
- Full pytest trong môi trường lúc đó: 403 passed, 1 skipped, còn 7 failed và 10 errors ở nhóm phụ thuộc `scikit-learn` chưa có trong môi trường; không ghi đây là full-suite pass.
- Ruff toàn repo còn 15 lỗi ở các vùng ngoài Module A; targeted Ruff cho các file A nêu trên pass.
- Chưa xác nhận luồng trình duyệt đầu-cuối hoặc thao tác reader trực tiếp trên Chrome/Edge/Firefox.

## 4. Phân định phần việc

- **Nam/người dùng:** cung cấp PDF nguồn và nội dung dataset, sửa nội dung thực tế của các câu hỏi/đáp án, chỉnh passage Q24, nhập API key và chạy benchmark Gemini.
- **Codex:** thay đổi luồng nhận tài liệu D→A, thêm loader xác minh `SafeAttachment`, đổi import PyMuPDF, kiểm tra schema/evidence, chẩn đoán lỗi benchmark và cập nhật báo cáo A.
- **Chưa được xác nhận:** tính đúng học thuật của toàn bộ gold answers; review thủ công vẫn cần thiết, đặc biệt các ghi chú trong dataset còn yêu cầu người xác nhận.

## 5. Ghi chú về transcript

Các prompt trong mục 1 ghi nguyên văn những yêu cầu chính còn có trong ngữ cảnh làm việc; phản hồi được trình bày dưới dạng bản ghi chi tiết về hành động/kết quả, không phải bản xuất raw từng câu trả lời của chatbot. 
