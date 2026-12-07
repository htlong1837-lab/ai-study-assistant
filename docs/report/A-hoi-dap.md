# SP2 — Phần A: Hỏi đáp tài liệu

*Người phụ trách: Nam. Tài liệu đặc tả chức năng, phương pháp, đánh giá và khảo sát cho Module A trong Báo cáo sản phẩm SP2 (Application Track), bám sát hợp đồng dữ liệu tại `core/contracts.py`, `specs/005-document-qna/` và kết quả benchmark trong `benchmarks/qa/`.*

---

## A.1. Bài toán và Phạm vi chức năng

### A.1.1. Bối cảnh và vấn đề của người học
Trong học tập đại học, sinh viên thường xuyên phải đọc các tài liệu PDF dài (giáo trình, slide bài giảng, đề bài đồ án) với nhiều thuật ngữ chuyên ngành hoặc đoạn diễn đạt trừu tượng. Khi gặp đoạn khó hiểu, quy trình phổ biến hiện nay tồn tại ba vấn đề:
1. **Thao tác thủ công rời rạc:** Sinh viên phải mở PDF ở một trình đọc riêng, sao chép đoạn văn bản sang cửa sổ chatbot khác rồi tự gõ lại câu hỏi, làm gián đoạn mạch đọc và dễ mất ngữ cảnh trang trước/sau.
2. **Rủi ro sai lệch và bịa trích dẫn (hallucination):** Các chatbot tổng quát dễ trả lời bằng kiến thức ngoài tài liệu hoặc tự suy diễn số trang/trích dẫn không tồn tại trong file gốc, khiến người học khó kiểm chứng.
3. **Rủi ro bảo mật khi nhận tài liệu từ email:** Đề bài và tài liệu học tập thường đi kèm email; nếu mở và phân tích trực tiếp tệp chưa được kiểm tra an toàn, hệ thống có nguy cơ xử lý tệp độc hại hoặc tệp bị sửa đổi ngoài ý muốn.

### A.1.2. Vai trò của Module A trong luồng hệ thống
Module A là điểm tiếp nhận tài liệu đầu vào sau cổng bảo mật và phục vụ đồng thời hai nhiệm vụ:
- **Hỏi đáp trực tiếp cho người học (Reader-first QA):** Cho phép đọc PDF trực tiếp trên giao diện, kéo thanh dọc giữa hai khung để mở rộng khung tài liệu; câu trả lời kèm trích dẫn trang có thể bấm nhảy tới đúng vị trí. Sau góp ý dùng thử, nhóm đã bỏ hộp hỏi nhanh khi bôi đen (Giải thích, Đơn giản hóa, Dịch, Định nghĩa, Hỏi…) cho giao diện gọn; hỏi cả tài liệu ngay trên trang dùng nút Ask Gemini của Chrome. Phần xử lý hỏi đáp có trích dẫn (`QAService`) vẫn giữ nguyên và là đối tượng của benchmark ở mục kiểm thử.
- **Cung cấp văn bản đã phân tích (`ParsedDocument`) cho Module B:** Tách nội dung theo từng trang đánh số từ 1 để Module B trích xuất yêu cầu bài tập, hạn nộp và phát hiện mâu thuẫn với email.

---

## A.2. Phương pháp, Lý do chọn và So sánh cơ sở

### A.2.1. Quy trình xử lý của Module A
Hệ thống kết hợp trình đọc PDF.js nhúng trực tiếp với pipeline hỏi đáp có hậu kiểm trích dẫn gồm 5 bước:

1. **Tiếp nhận an toàn và trích xuất theo trang (`loader.py`, `document_parser.py`):**
   - Chỉ nhận đối tượng `SafeAttachment` do Module D chuyển sang; kiểm tra file tồn tại, không rỗng và xác minh lại mã băm SHA-256 trước khi đọc.
   - Với file PDF (giới hạn 50 MB, tối đa 1000 trang), quá trình parse bằng `PyMuPDF` chạy trong tiến trình con riêng (`python -m modules.qa.pdf_parse_worker`) có timeout 60 giây để tránh treo ứng dụng.
   - Văn bản được chuẩn hóa Unicode NFC, tách ligature (`ﬁ`, `ﬂ`…), nối từ bị ngắt dòng bằng dấu gạch ngang nhưng vẫn giữ nguyên dấu tiếng Việt (`text_normalize.py`).

2. **Chọn ngữ cảnh theo hai chế độ (`qa_service.py`, `retrieval.py`):**
   - **Hỏi toàn tài liệu (`ask_question`):** Dùng hàm `rank_pages` tính điểm BM25 trên các trang có văn bản đọc được (≥ 20 ký tự), chọn tối đa 8 trang điểm cao nhất và mở rộng thêm ±1 trang liền kề để không đứt ý ở ranh giới trang.
   - **Hỏi theo đoạn chọn (`ask_about_selection`):** Khớp đoạn được chọn với trang hiện tại hoặc trang lân cận (`locate_selection`), gửi kèm cửa sổ ngữ cảnh ±1 trang và tối đa 12 lượt lịch sử gần nhất của riêng đoạn đó (`ThreadStore`).

3. **Sinh câu trả lời có cấu trúc và chống tiêm nhiễm prompt (`prompt.py`, `core/llm_client.py`):**
   - Nội dung câu hỏi, đoạn chọn và trang tài liệu được đóng gói trong các khối thẻ dữ liệu được JSON-escape (`_block`) kèm chỉ thị xem toàn bộ văn bản đầu vào là dữ liệu không tin cậy.
   - Gọi LLM qua `core/llm_client.py` (tắt disk cache dùng chung bằng `use_cache=False`), yêu cầu trả về JSON gồm `can_answer`, `answer` (bắt buộc bám tài liệu), `citations[{page_num, evidence_text}]`, và tách riêng `background_note` cho kiến thức nền bên ngoài (nếu có). Nếu JSON sai định dạng, hệ thống gửi lại tối đa 1 lượt prompt sửa lỗi (`build_repair_prompt`).

4. **Hậu kiểm trích dẫn trước khi hiển thị (`citation_verifier.py`):**
   - Hàm `verify_answer_citations` kiểm tra câu trả lời trên đúng tập trang đã gửi cho mô hình: từ chối nếu thiếu trích dẫn (`NO_CITATION`), sai trang ngữ cảnh (`CITATION_OUTSIDE_CONTEXT`), trích dẫn không có trong văn bản trang (`CITATION_NOT_FOUND`, dùng so khớp chính xác hoặc chuỗi con chung dài nhất với ngưỡng `0.90`), hoặc độ chồng lấp từ vựng giữa trích dẫn và câu trả lời quá thấp (`WEAK_SUPPORT`, ngưỡng `< 0.08`).
   - Nếu mô hình xác định không đủ căn cứ (`can_answer = false`), hệ thống trả lời từ chối rõ ràng thay vì bịa nội dung.

5. **Giao diện Reader-first (`views/qa.py`, `modules/qa/reader/`):**
   - Nhúng `pdfjs-dist@6.4.299` (đã vendor cục bộ, tắt scripting và eval, giải phóng canvas ngoài vùng nhìn 500 px) trong custom component Streamlit. Lớp văn bản PDF cho phép bôi đen và sao chép; thanh kéo giữa hai khung đổi độ rộng khung tài liệu (nhớ theo trình duyệt) và trang PDF tự vẽ lại theo khung mới. Hội thoại đã lưu theo từng đoạn vẫn hiển thị, bấm vào citation để nhảy tới đúng trang. Hộp hỏi nhanh khi bôi đen đã được bỏ (xem mục 1).

### A.2.2. Lý do chọn phương pháp và so sánh với cách làm cơ sở

| Phương án | Cơ chế chính | Ưu điểm | Hạn chế | Quyết định |
|---|---|---|---|---|
| **Baseline 1: Chatbot LLM không gắn tài liệu / không kiểm chứng trích dẫn** | Gửi thẳng câu hỏi hoặc nhồi đoạn text vào prompt, không ép trích dẫn nguyên văn và không có bước hậu kiểm | Cài đặt đơn giản, phản hồi nhanh | Dễ bịa thông tin khi tài liệu không đề cập; không trỏ được về trang PDF gốc; không có cơ chế từ chối chuẩn | **Không chọn** (dùng làm đối chứng về tính tin cậy) |
| **Baseline 2: Tự dựng hệ thống RAG (Embedding + Vector DB)** | Cắt văn bản thành chunk cố định, tạo vector embedding và truy vấn tương đồng ngữ nghĩa | Xử lý tốt kho nhiều tài liệu quy mô lớn | Tăng phụ thuộc hạ tầng lưu trữ vector; chia chunk dễ làm gãy cấu trúc trang `ParsedDocument` và khó đối chiếu chính xác từng trang | **Không chọn** (vượt phạm vi đồ án, không khớp ràng buộc xử lý trực tiếp theo trang) |
| **Phương án đề xuất (Module A)** | Đọc PDF theo trang (PyMuPDF + PDF.js) + lọc trang BM25 + LLM JSON có tách `background_note` + hậu kiểm `citation_verifier` | Giữ nguyên cấu trúc trang `ParsedDocument`; mọi câu trả lời đều phải vượt qua kiểm chứng trích dẫn trước khi hiển thị; đọc tài liệu ngay trong app, không cần tải về | BM25 phụ thuộc từ khóa trùng khớp; chưa xử lý được PDF scan chưa có lớp text | **Chọn** |

**Ghi chú kiểm chứng định lượng với baseline:** Bộ benchmark hiện mới thực nghiệm và đo số liệu trên **phương án đề xuất** (30 câu hỏi với Gemini); nhóm **chưa chạy thêm lượt đo định lượng đối chứng** cho Baseline 1 (chatbot không có tài liệu/không verifier) trên cùng 30 câu. Do đó, bảng trên là so sánh về mặt thiết kế và cơ chế kiểm soát độ tin cậy; việc chạy số liệu đối chứng được ghi vào phần hướng phát triển ở mục A.5.

---

## A.3. Tích hợp vào hệ thống

- **Đầu vào từ Module D (`D → A`):** Trang `views/qa.py` đã tắt hoàn toàn chức năng tải file trực tiếp; chỉ lọc và nhận các đối tượng `SafeAttachment` trong `st.session_state["qa_safe_attachments"]` sau khi `views/email_security.py` cho phép chuyển tiếp (`can_forward`). Hàm `load_safe_attachment` trong `modules/qa/loader.py` xác minh lại mã SHA-256 trước khi tạo `ParsedDocument` để bảo đảm tệp không bị thay đổi sau bước quét của D.
- **Đầu ra cho Module B (`A → B`):** Cung cấp `ParsedDocument` (danh sách `Page` có số trang bắt đầu từ 1 và văn bản đã làm sạch) qua `modules.qa.api.get_current_document(session_state)`.
- **Quản lý API key và dữ liệu phiên:** Khóa Gemini do người dùng tự nhập được lưu tạm trong `st.session_state["qa_api_key"]`, tự động xóa khi người dùng chuyển sang trang module khác (`app.py`), không ghi vào đĩa, cache chung hay structured log (`structured_logging.py` chỉ ghi metadata như `doc_id`, `question_id`, `model_used`, `source`, `latency_ms`, `status`). Cache câu trả lời đã `verified` chỉ tồn tại trong `st.session_state` của từng phiên (tối đa 200 mục), tuyệt đối không cache kết quả `local_fallback` hoặc kết quả bị từ chối.

---

## A.4. Thí nghiệm và Kết quả benchmark

### A.4.1. Bộ dữ liệu và thiết lập đo
- **Dataset (`benchmarks/qa/dataset.jsonl`):** Gồm **30 câu hỏi** trên giáo trình *Kinh tế chính trị Mác - Lênin* (PDF 198 trang, phạm vi nội dung trọng tâm từ trang 34–53), chia thành 3 nhóm: 12 câu toàn tài liệu (`whole_document`), 12 câu theo đoạn chọn (`passage`), và 6 câu không có trong tài liệu (`unanswerable`).
- **Xác nhận dữ liệu chuẩn:** Validator (`scripts/validate_qa_benchmark.py --full`) kiểm tra cấu trúc schema và sự tồn tại nguyên văn của `gold_evidence` / `passage_text` trên đúng trang PDF nguồn. Toàn bộ 30 bản ghi (`qa_01`–`qa_30`) cũng đã được người phụ trách rà soát lại `gold_answer`, `gold_pages` và `gold_evidence` theo PDF gốc (cập nhật xác nhận ngày `07/12/2026`).
- **Kiểm chứng trích dẫn trước và sau khi gọi LLM:** Trước khi gọi model, `scripts/run_qa_benchmark.py` kiểm tra toàn bộ `gold_pages`, `passage_text` và `gold_evidence` có trong PDF. Sau khi model trả lời, `verify_citations` kiểm tra trích dẫn của câu trả lời có nguyên văn trong tài liệu hay không (chỉ số `citation_verbatim_record_rate`, độc lập với mức khớp `gold_evidence`).

### A.4.2. Kết quả chạy Gemini thật (`run-20261119T100552Z.json`)
Lần chạy ngày **19/11/2026** dùng model **`gemini-3.5-flash-lite`** trên đủ 30 câu hỏi với PDF nguồn cục bộ. Có 29 câu tạo được kết quả đưa vào thống kê; riêng **`qa_08`** (*"Tiền có những chức năng nào?"*) bị `citation_verifier` từ chối vì hai citation do mô hình sinh ra không khớp nguyên văn ngữ cảnh đã gửi (`CITATION_NOT_FOUND`). Đây là lỗi chất lượng đầu ra của lần gọi model được bộ kiểm chứng bắt đúng theo thiết kế, không phải lỗi dữ liệu chuẩn.

| Loại câu | Kết quả | Exact match | Page hit | Khớp gold evidence | Citation verifier | Latency p50 / p95 |
|---|---:|---:|---:|---:|---:|---:|
| Toàn tài liệu | 11/12 được chấp nhận; 1/12 bị từ chối (`qa_08`) | 0% | 90,91% | 86,36% | 100% | 7,88 / 33,21 giây |
| Theo đoạn | 12/12 hoàn tất | 0% | 95,83% | 20,83% | 100% | 4,46 / 79,34 giây |
| Không thể trả lời | 6/6 hoàn tất; từ chối đúng 6/6 | — | — | — | — | 7,42 / 11,72 giây |

### A.4.3. Phân tích kết quả
1. **Độ tin cậy trích dẫn và khả năng từ chối:** `citation_verbatim_record_rate` đạt **100%** ở cả 23 câu trả lời được chấp nhận, và nhóm `unanswerable` từ chối đúng **6/6** (`abstain_precision = 1,0`, `unanswerable_abstain_rate = 1,0`), `fallback_rate = 0%`. Điều này cho thấy cơ chế `citation_verifier` chặn được các trích dẫn không có thật (như ca `qa_08`) và mô hình tuân thủ tốt nguyên tắc không bịa khi thiếu thông tin.
2. **Độ định vị trang (`Page hit`):** Đạt **90,91%** ở nhóm toàn tài liệu (chứng tỏ BM25 `rank_pages` + mở rộng ±1 trang định vị đúng vùng trang cần thiết) và **95,83%** ở nhóm theo đoạn.
3. **Chênh lệch `Khớp gold evidence` và `Exact match = 0%`:**
   - `answer_exact_match` so khớp nguyên văn chuỗi sau chuẩn hóa chứ chưa đánh giá tương đương ngữ nghĩa; câu trả lời diễn đạt lại tự nhiên nên tỉ lệ khớp tuyệt đối bằng 0% là hợp lý với loại metric này.
   - Ở nhóm theo đoạn (`passage`), `Khớp gold evidence` đạt **20,83%** trong khi `Citation verifier` vẫn **100%** vì mô hình thường trích dẫn một câu khác ngay trong đoạn được chọn thay vì đúng đúng câu ngắn ghi trong `gold_evidence`.
4. **Độ trễ và chi phí:** Độ trễ p50 ở mức **4,46–7,88 giây**, nhưng p95 ở nhóm `passage` lên tới **79,34 giây** (chịu ảnh hưởng của độ dài prompt/lượt retry từ phía API). Chi phí thực tế để `null` do runner chưa gắn bảng giá xác minh cho `gemini-3.5-flash-lite`.
5. **Kiểm thử tự động:** Bộ kiểm thử cục bộ ghi nhận `206 passed, 1 skipped` với coverage Module A đạt **86,94%** (`docs/module-a/status.md`, test JS bỏ qua cục bộ do máy chưa cài Node; CI có cài Node).

---

## A.5. Hạn chế và Hướng phát triển

**Hạn chế hiện tại:**
- **Chưa có OCR cho PDF scan và xử lý ảnh/công thức:** Nếu PDF không có lớp văn bản, hệ thống chỉ cảnh báo `EMPTY_PAGE` và từ chối thay vì nhận diện chữ từ ảnh; tương tự chưa hỗ trợ khoanh vùng ảnh/bảng biểu phức tạp để hỏi đáp.
- **Thước đo đánh giá câu trả lời còn đơn giản:** Metric `answer_exact_match` chỉ đo khớp chuỗi chuẩn hóa (0%), chưa phản ánh độ đúng ngữ nghĩa; chưa đo tổng chi phí token và chưa chạy thực nghiệm định lượng đối chứng với baseline chatbot không có tài liệu trên cùng bộ 30 câu.
- **Giới hạn của BM25 ở chế độ toàn tài liệu:** Nếu câu hỏi dùng từ đồng nghĩa khác hẳn từ khóa trong giáo trình, `rank_pages` có thể chọn thiếu trang liên quan.
- **Kiểm tra trình duyệt và luồng đầu–cuối:** Các thao tác reader PDF.js trên Chrome/Edge/Firefox, tài liệu dài 300 trang và luồng đầu–cuối `D → A → B` vẫn cần hoàn tất kiểm chứng thủ công theo `docs/module-a/manual-qa-checklist.md`.

**Hướng phát triển:**
- Tích hợp OCR cục bộ hoặc pipeline nhận diện vùng ảnh/công thức khi được cả nhóm thống nhất mở rộng `core` và `ParsedDocument`.
- Bổ sung đánh giá ngữ nghĩa (semantic similarity / LLM-as-a-judge) song song với exact match, ghi nhận token/chi phí thực tế và chạy lượt benchmark đối chứng với baseline không-tài-liệu.
- Hoàn tất checklist kiểm thử đa trình duyệt và thử nghiệm tải trên PDF dài nhiều cột.

---

## A.6. Khảo sát giải pháp hiện có (NotebookLM, ChatPDF)

*[Ghi chú kiểm chứng: Nhận xét về các công cụ thương mại dựa trên cơ chế phổ biến của nhóm công cụ đọc PDF qua chatbot; người phụ trách cần mở đối chiếu nhanh lại giao diện/tính năng hiện hành của NotebookLM và ChatPDF tại thời điểm nộp báo cáo.]*

### A.6.1. NotebookLM (Google)
- **Cơ chế:** Cho phép tải nhiều nguồn tài liệu (PDF, Google Docs, web…), lập chỉ mục toàn bộ nguồn và trả lời câu hỏi kèm trích dẫn nguồn để bấm mở lại đoạn tương ứng.
- **Ưu điểm:** Trải nghiệm hỏi đáp đa tài liệu tốt, có tính năng tóm tắt, tạo ghi chú/hướng dẫn học tập và trả lời bám sát tập nguồn đã tải.
- **Hạn chế khi đặt vào bài toán đồ án:** Hoạt động như một công cụ độc lập tách rời khỏi luồng nhận email bài tập của sinh viên; không kiểm tra bảo mật tệp đính kèm từ email trước khi nạp và không xuất dữ liệu chuẩn hóa sang hệ thống trích xuất deadline và lập lịch học.

### A.6.2. Công cụ upload PDF hỏi đáp thông thường (ChatPDF / chatbot đính kèm file)
- **Cơ chế:** Người dùng tự tải lên từng file PDF để hỏi đáp theo dạng hội thoại chat truyền thống, hoặc copy/paste từng đoạn văn bản vào khung chat.
- **Hạn chế:** Phần lớn không có tầng kiểm chứng trích dẫn nguyên văn độc lập trước khi hiển thị câu trả lời, không tách bạch phần dựa trên tài liệu với kiến thức ngoài, và không gắn với quy trình xác nhận nhiệm vụ học tập.

### A.6.3. Bảng so sánh tổng hợp

| Tiêu chí | NotebookLM | ChatPDF / Chatbot đính kèm PDF | Module A của nhóm |
|---|---|---|---|
| **Cổng kiểm soát an toàn trước khi đọc** | Không gắn cổng quét email | Không gắn cổng quét email | **Có** (chỉ nhận `SafeAttachment` từ Module D, kiểm tra SHA-256) |
| **Thao tác hỏi trên đoạn đang đọc** | Chọn nguồn & hỏi trong khung chat, bấm citation xem lại | Chủ yếu hỏi trong khung chat hoặc copy/paste | Đọc PDF ngay trong app (PDF.js) với khung tài liệu kéo rộng được; hỏi cả tài liệu qua Ask Gemini của Chrome; hội thoại đã lưu giữ theo từng đoạn (hộp hỏi nhanh khi bôi đen đã bỏ) |
| **Kiểm chứng trích dẫn trước khi hiển thị** | Có trích dẫn nguồn nội bộ của nền tảng | Tùy công cụ, thường không đảm bảo nguyên văn từng trang | **Có (`citation_verifier`)**, chặn hiển thị nếu không khớp ngữ cảnh |
| **Tách bạch kiến thức ngoài tài liệu** | Hạn chế theo nguồn nhưng không tách trường dữ liệu riêng | Thường trộn lẫn kiến thức pre-train | **Tách rõ** `answer` (có trích dẫn) và `background_note` |
| **Kết nối luồng tự động hóa học tập** | Không (ứng dụng khép kín) | Không | **Có** (xuất `ParsedDocument` sang Module B trích xuất bài tập → Module C xếp lịch) |
| **Kiểm soát khóa API & dữ liệu phiên** | Tài khoản đám mây bên thứ 3 | Lưu lịch sử trên server bên thứ 3 | **Khóa API giữ theo phiên**, tự xóa khi rời trang QA, không ghi nội dung tài liệu vào log |

**Kết luận:** Module A không nhằm thay thế toàn bộ tính năng quản lý tri thức đa nguồn của NotebookLM. Giá trị của Module A nằm ở mô hình **Reader-first có kiểm chứng trích dẫn** đặt trong **một luồng khép kín cho sinh viên**: kiểm tra an toàn từ email (D) → đọc và hỏi đáp trực tiếp trên PDF (A) → chuyển tiếp văn bản sạch sang trích xuất bài tập (B) và lập lịch tự động (C).
