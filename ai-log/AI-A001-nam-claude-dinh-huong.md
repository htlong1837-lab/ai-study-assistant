# AI-A001 — Đánh giá Module A, định hướng, khung kế hoạch (plan) cho Module A

| Trường thông tin | Nội dung |
|---|---|
| Mã tương tác | AI-A001 |
| Người thực hiện | Nam |
| Thời gian | 07/11/2026 - 09/11/2026 |
| Công cụ AI | Claude (Claude Sonnet 5.5), ứng dụng chat claude.ai, có đọc file tải lên và tạo file `.md`; **không** chạy trên repo, không chạy lệnh trong repo của nhóm. |
| Mục đích | Đánh giá không thiên kiến bản review Module A; lập kế hoạch sửa lỗi cho Codex/Antigravity thực thi; chọn hướng giao diện đọc PDF trực tiếp; điều chỉnh kế hoạch cho khớp kiến trúc chung của nhóm |
| Phạm vi file này | **Chỉ phần định hướng và khung dự án** (lượt 1–6). Không ghi ở đây: soạn bộ câu hỏi benchmark, chuẩn bị thư viện PDF.js cho Codex, định dạng dataset. Các phần đó ghi ở nhật ký riêng. |
| Prompt đầy đủ | Mục "Hội thoại" bên dưới (nguyên văn) |
| Phản hồi đầy đủ | Bên dưới tóm tắt chi tiết |
| Tệp đầu vào đã đưa cho AI | `ai.zip` (mã nguồn Module A, **AI không mở**); file review Module A (`.md`, dán vào hội thoại); `review-pr-2026-11-09.md` (nhận xét PR của trưởng nhóm) |
| Sản phẩm AI tạo ra | `PLAN_MODULE_A_FIXES.md` (đã sửa Phase 0 ở lượt 3); `PLAN_MODULE_B_READER_FIRST.md` (**không dùng nữa**, xem mục sai sót); `PLAN_MODULE_A_V2_READER.md` |
| Nhận xét, đánh giá | mô hình Claude hiểu tốt bối cảnh và các yêu cầu cũng như ý tưởng trong file được gửi tuy nhiên ban đầu Claude không hiểu phần công việc là code một module A với chức năng được bổ sung là bôi đen tài liệu và đọc ngay trong màn hình, thay vì để cùng một file công việc code module A thì Claude tách thành file riêng là module B, phải sửa lại thành một file mới trước khi đưa vào sử dụng |
| Nội dung được sử dụng | 2 file điều khiển là `PLAN_MODULE_A_FIXES.md` và `PLAN_MODULE_A_V2_READER.md` |
| Nội dung chỉnh sửa hoặc loại bỏ | bỏ plan "Module B"; bỏ task tách `llm_client.py`; những nhận định trong lượt 1 thấy không đúng sau khi đối chiếu code |
| Cách kiểm chứng | đối chiếu từng nghi vấn của lượt 1 với code thật; đọc lại `review-pr-2026-11-09.md` rồi tick từng mục ở Phase G; chạy `pytest` ở gốc repo; hỏi trưởng nhóm các điểm đánh dấu `BLOCKED` |
| Kết quả áp dụng | Codex đã đọc cả 2 file và gộp chung lại thành 1 file `PLAN_MODULE_A.md` và thực thi lệnh triển khai, Codex đã hoàn thiện đủ các phrase được liệt kê trong file nhưng ở mỗi phrase vẫn còn các phần còn thiếu chủ yếu là công việc của người tạo là đưa dữ liệu thật và kiểm chứng thật |

## Phân định đóng góp (ai đưa ra ý gì)

| Nội dung | Nguồn |
|---|---|
| Yêu cầu đánh giá không thiên kiến và đưa định hướng | Nam |
| Danh sách vấn đề và mức độ nghiêm trọng ở lượt 1 | AI, suy ra từ mô tả trong file review (chưa đối chiếu code) |
| Quyết định chuyển sang "người dùng tự nhập API key" | Nam yêu cầu; AI viết lại Phase 0 và các mục liên quan |
| **Ý tưởng reader-first** (đọc PDF trực tiếp, bôi đen đoạn chưa hiểu để hỏi AI, không copy/paste) | **Nam**. AI chỉ đánh giá tính khả thi và đưa 3 phương án kỹ thuật |
| Chọn hướng 2 (PDF.js trong Streamlit custom component) | Nam chọn trong 3 phương án AI đưa ra |
| Quyết định giới hạn phạm vi ở Module A, không làm thành app riêng | Nam, theo nhận xét của trưởng nhóm |
| Thiết kế chi tiết các task, giao thức sự kiện, tách `answer` và `background_note` | AI đề xuất; Nam chưa đánh giá, xem phần đánh giá ở trên |

## Hội thoại (prompt nguyên văn, phản hồi tóm tắt)

| Lượt | Prompt của Nam | Phản hồi của AI (tóm tắt) |
|---|---|---|
| 1 | "đọc file review đánh giá module A không thiên kiến + định hướng" (kèm `ai.zip` và file review Module A) | AI chỉ đọc file review, **không mở `ai.zip`** và nói rõ điều đó. Kết luận: prototype chạy được end-to-end, kiến trúc tách tầng tốt, nhưng chưa "hoàn thành" như review ghi vì dấu ✅ nghĩa là "có code", chưa phải "đã đo và đạt". Vấn đề nghiêm trọng nêu ra: khóa API hardcode, `answer_id` có thể trùng, số liệu SC-001/002/003 không phản ánh chất lượng thật, tên model đáng ngờ. Vấn đề trung bình: không chunking, chuẩn hóa text sơ sài với tiếng Việt, không OCR, loader chưa an toàn, chưa chống prompt injection, test mỏng. Đề xuất 4 giai đoạn và đề nghị mở `ai.zip` để kiểm chứng. |
| 2 | "hãy soạn một plan chi tiết (file md) để antigravity giải quyết tất cả vấn đề này" | Tạo `PLAN_MODULE_A_FIXES.md`: 5 phase, 24 task (Phase 0 khẩn cấp; Phase 1 làm số liệu đáng tin; Phase 2 độ bền; Phase 3 refactor; Phase 4 test/CI), mỗi task có file liên quan, việc cần làm, tiêu chí hoàn thành. Có quy tắc cho agent (xác minh trước khi sửa, không bịa đáp án benchmark hay giá model) và mục việc người dùng phải tự làm. |
| 3 | "sửa giai đoạn 0 thành sử dụng API của người dùng tự nhập" | Viết lại Phase 0: người dùng tự nhập key ở giao diện, key chỉ nằm trong `session_state`, không ghi đĩa/log/cache, không dùng singleton để tránh lộ key giữa các phiên; script dùng `--api-key` hoặc nhập ẩn. Đồng bộ các mục liên quan. Cảnh báo key vẫn đi qua server nên cần HTTPS khi deploy. |
| 4 | "Tôi muốn là người dùng có thể đọc file trực tiếp luôn xong chỗ nào không hiểu, chỗ nào cần hỏi thì gọi AI, copy dòng đó để AI trả lời luôn, chứ nếu chỉ up file pdf rồi hỏi như hiện tại thì notebookllm đã làm được từ lâu rồi. Điều này có khả thi không?" | Trả lời là khả thi; khó nhất là bắt đoạn người dùng bôi đen. Đưa 3 hướng: (1) hiển thị đoạn chữ đã trích kèm nút hỏi; (2) custom component Streamlit nhúng PDF.js; (3) web app riêng React + FastAPI. Nêu hạn chế: PDF scan, công thức/bảng, chọn chữ trên điện thoại. Khuyến nghị hướng 2. |
| 5 | "hướng 2 hợp lý nhé, bạn có thể soạn cho tôi file plan md dựa trên file plan module a fixes để tiện cho việc code trong vscode với codex không?" | Tạo `PLAN_MODULE_B_READER_FIRST.md` (29 task, phase R0–R5): component v1 viết JS thuần, sự kiện có `event_id` để chống xử lý lặp khi Streamlit rerun, tách `answer` (bắt buộc trích dẫn) và `background_note` (kiến thức ngoài tài liệu), luồng hội thoại theo từng đoạn, bảng kiểm tra tiên quyết từ plan Module A, kèm `AGENTS.md` mẫu, cấu hình VS Code, mẫu prompt cho Codex. |
| 6 | "bạn đọc cái nhận xét này của trưởng nhóm của tôi nhé, tôi chỉ làm một module trong chương trình, việc làm thành app sẽ dẫn tới lỗi sai đã mắc phải. tôi đã nhờ codex sửa các lỗi trong file review này rồi, mà phần của tôi chỉ có module A thôi còn file bạn mới tạo tách ra thành module B, tôi chỉ yêu cầu bạn bổ sung vào file plan module a fixes, chỗ nào liên quan đến tính năng đọc file và trả lời câu hỏi ấy thì thay bằng ý tưởng mới. Trong file plan module a fixes thì tôi đã làm xong phrase 0 rồi đang soạn file phrase 1. Thì bạn tạo cho tôi file plan để tôi cho codex làm" (kèm `review-pr-2026-11-09.md`) | Đọc nhận xét PR của trưởng nhóm và viết lại thành `PLAN_MODULE_A_V2_READER.md`: ràng buộc kiến trúc chung (`modules/qa/`, `views/qa.py`, dùng `core/contracts.py` và `core/llm_client.py`, không sửa contracts mà ghi `CONTRACT_REQUESTS.md`, `pytest` chạy ở gốc repo, khóa `session_state` có tiền tố `qa_`, nhật ký `AI-A…`); Phase G (cổng merge, hạn 10/11, chỉ xác minh); Phase 0 giữ là đã xong; Phase 1–5 (nền tin cậy, backend reader, giao diện reader, đo lường, test/tài liệu/nhật ký AI). Có bảng đối chiếu plan cũ sang plan mới, bỏ task tách `llm_client.py`, không thêm thư viện Python. Các điều chưa biết về repo được đánh dấu `[VERIFY]` hoặc `BLOCKED` thay vì đoán. Nêu rõ file "Module B" trước đó không dùng nữa. |

## Các sai sót và hạn chế của AI trong phần này (dữ kiện để Nam đánh giá)

1. **Lượt 1 chưa đối chiếu code.** Các nhận định như `answer_id` trùng, key hardcode, verifier chỉ kiểm tra nguyên văn đều suy ra từ mô tả trong file review, không đọc từ `ai.zip`. AI đã nói rõ điều này, nhưng kết luận vẫn cần Nam kiểm chứng.
2. **Đặt tên "Module B" cho tính năng reader (lượt 5) là sai với nhóm.** "Module B" là module Trích xuất của Duy, và plan giả định Module A là một ứng dụng Streamlit riêng. Cả hai trái kiến trúc chung, và chỉ được phát hiện khi Nam gửi nhận xét của trưởng nhóm ở lượt 6. Nguyên nhân: AI không biết cấu trúc repo và cách chia module của nhóm lúc viết plan.
3. **Plan Module A bản đầu có task không phù hợp:** task tách `llm_client.py` thành thư mục `llm/` mâu thuẫn với việc `core/llm_client.py` là file dùng chung. Đã bỏ ở plan v2.
4. **Plan v2 vẫn có phần chưa biết về repo** (cách `core/llm_client.py` nhận key, cách các module trao đổi `ParsedDocument`, convention đăng ký view vào `app.py`). AI đánh dấu `[VERIFY]`/`BLOCKED` ở task G.3, G.4 và cần Nam hoặc trưởng nhóm xác nhận, không phải thông tin đã kiểm chứng.

## Phần còn phải kiểm chứng

- Mọi nghi vấn ở lượt 1 so với code thật, đặc biệt `answer_id`, khóa API trong test, cách tạo evidence ở fallback.
- Tên model Gemini và bảng giá trong code (AI chỉ nêu nghi vấn, chưa tra danh sách model hiện hành).
- Tính khả thi của PDF.js trong Streamlit custom component: AI **chưa chạy thử**, phần giao diện cần kiểm tra thủ công trên trình duyệt; khả năng chọn chữ trên điện thoại chưa được cam kết.
- Nhận định ở lượt 4 rằng cách làm này khác với "upload PDF rồi hỏi" như NotebookLM: AI **chưa đối chiếu** với tính năng hiện tại của NotebookLM. Nam cần tự kiểm tra trước khi đưa vào báo cáo như một điểm khác biệt.
- Ước lượng số task và độ khó của các plan: chưa có Codex chạy thử nên chưa kiểm chứng.
- Các điểm của plan v2 cần trưởng nhóm xác nhận: cách nhận API key ở `core/llm_client.py` so với thiết kế "người dùng tự nhập", và convention trao `ParsedDocument` giữa các module.
