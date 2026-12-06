# AI-B001 — Nhật ký sử dụng AI: Lập kế hoạch, đặc tả Spec-kit, triển khai CSDL, Chuẩn hóa thời gian, Trích xuất, Giao diện và Đo lường Benchmark Module B

| Trường thông tin | Nội dung |
|---|---|
| Mã tương tác | AI-B001 |
| Người thực hiện | Duy |
| Thời gian | 2026-11-08 đến 2026-11-15 (hoàn thành 7 Phase và hợp nhất thành công với nhánh `main`) |
| Công cụ AI | Antigravity (Google Gemini 3.8 Flash), môi trường Agentic IDE có quyền chạy lệnh shell và thao tác file |
| Mục đích tổng quan | Lập kế hoạch, review chức năng, sinh tài liệu Spec-kit, triển khai toàn bộ từ Phase 1 đến Phase 7 của Module B: Trích xuất yêu cầu bài tập, giải quyết xung đột git và bảo đảm toàn bộ hệ thống đạt 100% test pass sau merge. |

---

## Chi tiết từng lượt tương tác (theo chuẩn 7 mục)

### Lượt 1 — Tạo file review đầy đủ chức năng Module B
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-08 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Lập bản review/đặc tả chi tiết chức năng Module B bám sát kế hoạch 5 tuần, phân công 46h và hợp đồng dữ liệu.
3. **Nội dung đầy đủ của prompt:**
   > *"Từ file plan của project, hãy tạo 1 file review đầy đủ chức năng của module 'Trích xuất yêu cầu bài tập'"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Phân tích plan tổng thể, khởi tạo `docs/report/B-trich-xuat.md` cấu trúc tương đồng `C-lap-lich.md` với đầy đủ 10 chức năng (FR-B01 đến FR-B10), cập nhật liên kết trong `docs/report/SP2-bao-cao-san-pham.md`.
5. **Đánh giá của nhóm về câu trả lời:** Đầy đủ, bám sát hợp đồng dữ liệu `core/contracts.py` và đúng cấu trúc báo cáo SP2 của nhóm.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận toàn bộ nội dung `docs/report/B-trich-xuat.md`; chưa cần loại bỏ phần nào.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Dùng làm tài liệu đặc tả chức năng chính thức cho Module B và phần B trong báo cáo SP2.

---

### Lượt 2 — Review Master Plan và tạo các file plan con
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-08 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Đánh giá độ khả thi của Master Plan và phân rã thành các file kế hoạch con chi tiết, độc lập cho từng phase trước khi code.
3. **Nội dung đầy đủ của prompt:**
   > *"Đây là file plan cho module B của mình. Hãy review lại và tạo ra các file plan con trước khi code nhé"* (kèm tài liệu PLAN TRIỂN KHAI Module B)
4. **Nội dung đầy đủ của phản hồi từ AI:** Phân tích đối chiếu Master Plan với repo; tạo 9 kế hoạch con (`00-recon-setup.md` đến `08-integration-demo.md`) và chỉ mục `README.md` trong `docs/module_b/plans/`, đồng thời tạo `plan.md` và `tasks.md` theo chuẩn Spec-kit.
5. **Đánh giá của nhóm về câu trả lời:** Tốt, phân tách rõ tiêu chí nghiệm thu cho từng giai đoạn.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận bộ kế hoạch con; điều chỉnh quy ước tên thư mục từ `modules/b_extraction/` sang `modules/extraction/` để khớp với cấu trúc có sẵn trong repo.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Làm lộ trình triển khai chi tiết cho các lượt code Phase 1–7.

---

### Lượt 3 — Khởi tạo đặc tả Spec-kit (`spec.md`)
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-08 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Khởi tạo tài liệu đặc tả tính năng (`spec.md`) theo chuẩn quy trình Spec-kit, định vị user stories và tiêu chí đo lường.
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-specify Xây dựng Module B Trích xuất yêu cầu bài tập từ email/văn bản đầu vào, trích xuất các thông tin như tiêu đề, hạn nộp và nội dung chi tiết.`
4. **Nội dung đầy đủ của phản hồi từ AI:** Chạy quy trình `speckit-specify`: thiết lập `specs/004-assignment-extraction/spec.md` với 4 User Stories (P1 đến P2), 12 Functional Requirements, 5 Success Criteria, và hoàn thành checklist kiểm định `checklists/requirements.md` đạt 16/16 mục.
5. **Đánh giá của nhóm về câu trả lời:** Đặc tả chặt chẽ, rõ ràng giữa các mức ưu tiên P1 và P2.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận toàn bộ `spec.md` và checklist nghiệm thu.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Làm cơ sở đầu vào cho bước lập kế hoạch kỹ thuật (`/speckit-plan`).

---

### Lượt 4 — Lập kế hoạch kỹ thuật (`/speckit-plan`)
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-08 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Lập kế hoạch kỹ thuật, thiết kế kiến trúc, nghiên cứu công nghệ và hợp đồng API theo chuẩn Spec-kit.
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-plan`
4. **Nội dung đầy đủ của phản hồi từ AI:** Tạo đầy đủ bộ tài liệu thiết kế trong `specs/004-assignment-extraction/` (`research.md`, `data-model.md`, `contracts/extraction-api.md`, `quickstart.md`), ghi nhận các quyết định kỹ thuật cốt lõi (Hybrid Pipeline, Chuẩn hóa thời gian tất định, Evidence Grounding, CSDL SQLite 6 bảng).
5. **Đánh giá của nhóm về câu trả lời:** Kiến trúc hợp lý, tuân thủ 5 nguyên tắc Hiến pháp dự án.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận thiết kế; giữ nguyên `core/contracts.py` không sửa đổi trực tiếp.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Làm bản thiết kế chuẩn để sinh danh sách nhiệm vụ và cài đặt CSDL, module trích xuất.

---

### Lượt 5 — Sinh danh sách công việc (`/speckit-tasks`)
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-08 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Sinh danh sách công việc (`tasks.md`) có thứ tự phụ thuộc, phân rã theo User Story và đánh dấu các task chạy song song.
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-tasks`
4. **Nội dung đầy đủ của phản hồi từ AI:** Khởi tạo và hoàn thiện `specs/004-assignment-extraction/tasks.md` gồm 35 nhiệm vụ chi tiết từ T001 đến T035, phân tầng từ Setup, Foundational đến từng User Story theo định dạng `[ID] [P?] [Story]`.
5. **Đánh giá của nhóm về câu trả lời:** Phân rã công việc rõ ràng, dễ theo dõi tiến độ từng Phase.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận toàn bộ 35 task T001–T035.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Dùng làm checklist triển khai từ Phase 1 đến Phase 7.

---

### Lượt 6 — Triển khai Phase 1 & Phase 2
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-09 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Cài đặt mã nguồn thực tế cho Phase 1 (Setup) và Phase 2 (Foundational).
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-implement Phase1, Phase 2`
4. **Nội dung đầy đủ của phản hồi từ AI:** Triển khai hoàn tất: cập nhật `.gitignore`, tạo `RECON.md`, `CONTRACT_REQUESTS.md`, `semester.example.yaml`, `db/schema.sql`, `db/repository.py`, `schemas.py`, `gate.py`, bộ 62 test cases `eval/datetime_cases.yaml`, `datetime_normalizer.py`. Chạy pytest và sửa lỗi phát hiện được (trong đó có lỗi regex `"sau"` trong `"tuần sau"`).
5. **Đánh giá của nhóm về câu trả lời:** Tốt, động cơ chuẩn hóa ngày giờ tiếng Việt chạy tất định và có bộ test tham số hóa đầy đủ.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận mã nguồn; điều chỉnh regex thứ trong tuần trong `datetime_normalizer.py` để tránh bắt nhầm `"sau"` trong `"tuần sau"`.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Tạo nền tảng CSDL SQLite 6 bảng, cổng bảo mật và bộ chuẩn hóa thời gian dùng cho toàn bộ Module B.

---

### Lượt 7 — Kiểm tra tuân thủ cấu trúc repo & `core.mocks`
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-09 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Thẩm định và kiểm tra chéo việc tuân thủ cấu trúc repo, nguồn dữ liệu giả lập `core.mocks` và kết quả kiểm thử tự động.
3. **Nội dung đầy đủ của prompt:**
   > *"Phase1 và phase 2 có lấy dữ liệu đầu vào từ core.mocks (ví dụ module C: mocks.tasks()), viết logic trong modules/<module>/, giao diện trong views/<module>.py không? Pytest đã pass chưa?"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Trả lời và chứng minh: (1) Lấy đầy đủ từ `mocks.emails()`, `mocks.documents()` và `mocks.tasks()`; (2) Logic hoàn toàn nằm trong `modules/extraction/` và `db/`, UI nằm trong `views/extraction.py`; (3) Báo cáo số liệu pytest tại thời điểm kiểm tra.
5. **Đánh giá của nhóm về câu trả lời:** Rõ ràng, bám sát cấu trúc chung của dự án.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận báo cáo đối chiếu; tiếp tục bổ sung test cho phần LLM extractor ở lượt sau.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Xác nhận Module B tuân thủ đúng chuẩn kiến trúc chung để tích hợp với các module khác.

---

### Lượt 8 — Sửa lỗi boolean JSON trong `test_extractor.py`
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-09 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Khắc phục lỗi cú pháp boolean JSON `false`/`true` trong dict Python tại `tests/extraction/test_extractor.py` để bộ test LLM extractor chạy chuẩn xác.
3. **Nội dung đầy đủ của prompt:**
   > *"5 test hỏng trong tests/extraction/test_extractor.py (dòng 83, 124, 153, 178, 207). Trong dict Python đang viết false/true kiểu JSON, phải sửa thành False/True. Lỗi nhỏ, nhưng hiện phần trích xuất bằng LLM chưa có test nào chạy được. Sửa xong chạy pytest để chắc 5 test pass thật."*
4. **Nội dung đầy đủ của phản hồi từ AI:** Sửa toàn bộ 5 vị trí boolean trong `test_extractor.py` thành `False`/`True`. Chạy lại `pytest tests/extraction/test_extractor.py -v` đạt **6/6 test pass**, nâng tổng số test của Module B lên **79/79 passed**.
5. **Đánh giá của nhóm về câu trả lời:** Khắc phục chính xác, nhanh chóng và có chạy lại test xác minh.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận bản sửa lỗi trong `tests/extraction/test_extractor.py`.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Bảo đảm toàn bộ test trích xuất LLM và Evidence Grounding hoạt động thực sự.

---

### Lượt 9 — Đổi tên nhật ký sang `AI-B001`
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-09 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Chuẩn hóa định danh mã nhật ký theo quy ước phân hệ Module B (`AI-B001`), tránh xung đột với nhật ký `AI-002` của bạn Long (Module C).
3. **Nội dung đầy đủ của prompt:**
   > *"Đổi tên ai-log/AI-002-duy-antigravity-code.md thành AI-B001-duy-antigravity-code.md, vì mã AI-002 đã là nhật ký của Long. Sửa cả mã ghi bên trong file"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Thực hiện đổi tên file bằng lệnh git và chỉnh sửa toàn bộ các tham chiếu mã tương tác bên trong file từ `AI-002` thành `AI-B001`.
5. **Đánh giá của nhóm về câu trả lời:** Đúng yêu cầu, không làm mất lịch sử git.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận đổi tên và cập nhật mã `AI-B001`.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Đồng bộ quy ước đặt tên nhật ký AI toàn nhóm.

---

### Lượt 10 — Triển khai Phase 3 đến Phase 7
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-10 đến 2026-11-11 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Cài đặt toàn bộ 5 Phase còn lại của Module B: Workflow trích xuất (Phase 3), Máy trạng thái duyệt Task & UI (Phase 4), Rubric & Chi tiết nộp (Phase 5), So khớp & Mâu thuẫn (Phase 6), Benchmark & Demo (Phase 7).
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-implement Phase 3, Phase 4, Phase 5, Phase 6 vaf Phase 7. Các Phase phải lấy dữ liệu đầu vào từ core.mocks (ví dụ module C: mocks.tasks()), viết logic trong modules/<module>/, giao diện trong views/<module>.py. Pytest phải pass 100%`
4. **Nội dung đầy đủ của phản hồi từ AI:** Triển khai hoàn chỉnh mã nguồn và test: `modules/extraction/` (`workflow.py`, `matcher.py`, `conflicts.py`), `views/extraction.py`, `eval/metrics.py`, 20 mẫu `eval/gold/*.example.json`, `eval/run_eval.py`, `tests/extraction/test_e2e_flow.py`, `docs/module_b/DEMO.md`. Kết quả: **101/101 test extraction passed**, **9/9 test pages passed**.
5. **Đánh giá của nhóm về câu trả lời:** Hoàn chỉnh đầy đủ các tính năng cốt lõi, có benchmark tự động và test E2E.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận mã nguồn; điều chỉnh `token_similarity` trong `matcher.py` (Containment 0.7 + Jaccard 0.3, ngưỡng 0.55) và sửa mock `FakeDemoLLMClient` trong `test_e2e_flow.py` để tránh bị ảnh hưởng bởi từ khóa trong few-shot prompt.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Đưa toàn bộ luồng Module B từ trích xuất, phát hiện mâu thuẫn, dời hạn đến xác nhận Task vào ứng dụng Streamlit và bộ benchmark.

---

### Lượt 11 — Kiểm tra xung đột giữa 7 Phase
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-11 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Thẩm định tính tương thích kiến trúc, logic CSDL, máy trạng thái và hợp đồng dữ liệu giữa cả 7 Phase sau khi hoàn thiện.
3. **Nội dung đầy đủ của prompt:**
   > *"7 Phase có bị xung đột với nhau không"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Phân tích và chứng minh 7 Phase hoàn toàn không xung đột mà bổ trợ lũy tiến: Schema 6 bảng nhất quán, máy trạng thái tuân thủ Nguyên tắc I, hợp đồng chung giữ nguyên vẹn, UI phân tầng rành mạch và toàn bộ 101 test extraction cùng test E2E 4 bước pass 100%.
5. **Đánh giá của nhóm về câu trả lời:** Phân tích rõ ràng, có dẫn chứng từ schema và kết quả test.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận kết quả thẩm định.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Yên tâm chuyển sang bước hợp nhất nhánh `main`.

---

### Lượt 12 — Xử lý conflict `.gitignore` khi merge `main`
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-15 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Giải quyết xung đột git trên file `.gitignore` khi merge nhánh `main` (chứa Module A và D) vào nhánh `002-module-extraction`.
3. **Nội dung đầy đủ của prompt:**
   > *"Xử lí conflict ở file .gitignore để có thể merge main vào 002-module-extraction"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Đọc git diff, hợp nhất trọn vẹn `.gitignore`: giữ lại ngoại lệ fixtures của Module A, thư mục private benchmark và bổ sung `eval/results/` của Module B. Commit thành công merge `2043d70`.
5. **Đánh giá của nhóm về câu trả lời:** Xử lý sạch sẽ, không làm mất quy tắc ignore của bất kỳ module nào.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận bản hợp nhất `.gitignore`.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Hoàn thành merge `main` vào nhánh phát triển Module B.

---

### Lượt 13 — Kiểm tra lại conflict trong `.gitignore`
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-15 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Kiểm tra kỹ lưỡng xem file `.gitignore` và toàn bộ workspace còn sót dấu vết xung đột (conflict markers) hay không.
3. **Nội dung đầy đủ của prompt:**
   > *"Kiểm tra file .gitignore còn xung đột không"*
4. **Nội dung đầy đủ của phản hồi từ AI:** Chạy `git status` và `git grep -n "<<<<<<<"`, xác nhận 100% không còn conflict marker nào, working tree hoàn toàn sạch sẽ (`nothing to commit, working tree clean`).
5. **Đánh giá của nhóm về câu trả lời:** Chính xác, có kiểm chứng bằng lệnh git.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận kết quả kiểm tra.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Đảm bảo repository sạch trước khi chạy toàn bộ test suite sau merge.

---

### Lượt 14 — Chạy Pytest toàn dự án và sửa lỗi sau merge
1. **Thời gian thực hiện và công cụ AI sử dụng:** 2026-11-15 | Antigravity (Google Gemini 3.8 Flash)
2. **Mục đích của tương tác:** Chạy toàn bộ test suite dự án sau khi merge với `main` và khắc phục triệt để mọi lỗi phát sinh.
3. **Nội dung đầy đủ của prompt:**
   > `/speckit-implement Chạy Pytest và sửa các test bị lỗi`
4. **Nội dung đầy đủ của phản hồi từ AI:** Phát hiện lỗi thiếu thư viện `fitz` (PyMuPDF) của Module A khi collect test, tiến hành cài đặt bổ sung `pymupdf`, `scikit-learn`, `joblib`. Chạy lại toàn bộ test suite: **498/498 tests passed 100%** trên toàn bộ 4 module (Module A, B, C, D).
5. **Đánh giá của nhóm về câu trả lời:** Xử lý dứt điểm lỗi môi trường sau merge, toàn bộ hệ thống đạt 100% pass.
6. **Nội dung được chấp nhận, điều chỉnh hoặc loại bỏ và lý do:** Chấp nhận việc cài đặt bổ sung thư viện phụ thuộc theo `requirements.txt`.
7. **Cách thức áp dụng vào sản phẩm hoặc nghiên cứu:** Xác nhận toàn bộ 4 module hoạt động ổn định cùng nhau trên nhánh `002-module-extraction`.

---

## Các lần AI tự phát hiện sai và sửa trong phiên (Dữ kiện đánh giá)

1. **Lỗi va chạm từ vựng trong chuẩn hóa ngày giờ tiếng Việt:**
   - *Hiện tượng:* Khi chạy kiểm thử ca `"chủ nhật tuần sau"`, kết quả trả về thứ Sáu tuần sau (`2026-11-13`) thay vì Chủ Nhật (`2026-11-15`).
   - *Nguyên nhân:* Regex tìm thứ Sáu bắt từ khóa `"sau"` vô tình khớp với chữ `"sau"` trong cụm từ `"tuần sau"`.
   - *Khắc phục:* Viết lại danh sách regex thứ trong tuần có thứ tự ưu tiên chặt chẽ. Sau khi sửa, 61/61 ca test tham số hóa pass 100%.
2. **Xử lý thiếu thư viện phụ thuộc:**
   - *Hiện tượng:* Khi chạy `pytest`, môi trường thiếu `dotenv`, `pydantic`, `pyyaml`, `streamlit`, `ortools`.
   - *Khắc phục:* Cài đặt bổ sung qua pip, đưa test suite về trạng thái hoạt động ổn định.
3. **Tuân thủ quy ước vị trí thư mục:**
   - *Hiện tượng:* Master Plan ban đầu ghi `modules/b_extraction/`, nhưng repo đã có sẵn `modules/extraction/`.
   - *Khắc phục:* Áp dụng quy tắc "Code trong repo thắng", cài đặt toàn bộ logic vào `modules/extraction/` và ghi nhận trong `RECON.md`.
4. **Lỗi boolean JSON `false`/`true` trong test mock Python dict:**
   - *Hiện tượng:* Trong `tests/extraction/test_extractor.py`, dict Python mock LLM bị viết thành `false`/`true` thay vì `False`/`True`.
   - *Khắc phục:* Sau khi Duy chỉ ra, AI sửa đồng loạt 5 vị trí thành `False`/`True`, giúp toàn bộ test case extractor chạy thành công.
5. **Thuật toán Token Similarity trong bộ so khớp bài tập (`matcher.py`):**
   - *Hiện tượng:* Khi so sánh `"Báo cáo SP1 AI"` với `"Báo cáo SP1 môn Trí tuệ nhân tạo"`, Jaccard thuần túy chỉ đạt 0.33 (dưới ngưỡng 0.65).
   - *Khắc phục:* Kết hợp Containment (`0.7`) và Jaccard (`0.3`), hạ ngưỡng an toàn xuống `0.55`.
6. **Mock LLM trong bài kiểm thử E2E bị ảnh hưởng bởi Few-shot Examples:**
   - *Hiện tượng:* `FakeDemoLLMClient` dùng `if "dời hạn" not in prompt`, nhưng `build_extraction_prompt()` luôn chèn ví dụ mẫu chứa từ "dời hạn".
   - *Khắc phục:* Kiểm tra chính xác ID email hoặc tiêu đề bài viết (`e-step1` vs `e-step2`).
7. **Lỗi import cờ phân giải thời gian trong `conflicts.py`:**
   - *Hiện tượng:* `conflicts.py` ban đầu thử import `ResolutionType` không tồn tại từ `datetime_normalizer.py`.
   - *Khắc phục:* Chuyển sang kiểm tra thuộc tính `flags: list[str]` của `NormalizedDeadline`.
8. **Lỗi thiếu thư viện PyMuPDF (`fitz`), scikit-learn sau khi merge `main`:**
   - *Hiện tượng:* `tests/qa/conftest.py` báo `ModuleNotFoundError: No module named 'fitz'`.
   - *Khắc phục:* Cài đặt `pymupdf`, `scikit-learn`, `joblib`, đưa toàn bộ 498 test của hệ thống về trạng thái pass 100%.

---

## Phần kiểm chứng và trạng thái hiện tại

- **Cơ sở dữ liệu:** `tests/extraction/test_repository.py` (7 tests) — pass 100%.
- **Động cơ ngày giờ:** `tests/extraction/test_datetime_normalizer.py` (61 tests) — pass 100%.
- **Cổng an toàn & Schemas:** `tests/extraction/test_gate_and_schemas.py` (5 tests) — pass 100%.
- **Bộ trích xuất LLM & Evidence Grounding:** `tests/extraction/test_extractor.py` (7 tests) — pass 100%.
- **Bộ so khớp & Mâu thuẫn:** `tests/extraction/test_conflicts.py` (7 tests) — pass 100%.
- **Máy trạng thái & Phê duyệt:** `tests/extraction/test_workflow.py` (7 tests) — pass 100%.
- **Chỉ số Benchmark:** `tests/extraction/test_metrics.py` (6 tests) — pass 100%.
- **Tích hợp Luồng Đầu - Cuối:** `tests/extraction/test_e2e_flow.py` (1 test) — pass 100%.
- **Giao diện Streamlit:** `tests/test_pages.py` (9 tests) — pass 100%.
- **Tổng kết kiểm thử tự động toàn hệ thống:**
  - `tests/extraction/` (Module B): **101/101 tests passed 100%**.
  - Toàn bộ repo (`tests/` gồm cả Module A, B, C, D): **498/498 tests passed 100%** trong 73.65 giây.
  - Benchmark Hybrid (`eval/run_eval.py`, chạy mô phỏng / không gọi LLM thật): Field Macro F1 đạt **100%**, Conflict F1 đạt **100%**, độ trễ trung bình **0.6 ms/mẫu** trên trọn bộ 20 bài tập giả định.
