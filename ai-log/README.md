# Nhật ký sử dụng AI (SP3)

Bắt buộc theo đề bài mục II. Mỗi phiên dùng chatbot cho đồ án = một file `AI-XXX-<ten>.md`
theo [TEMPLATE.md](TEMPLATE.md), ghi **ngay sau phiên**.

- Mã tăng dần toàn nhóm, không trùng. Lấy mã kế tiếp trong bảng dưới rồi thêm dòng của mình.
- Dán nguyên văn prompt và phản hồi; hội thoại dài có thể xuất file gốc và đính kèm.
- Phần "Nhận xét", "Chỉnh sửa/loại bỏ", "Cách kiểm chứng" do **người dùng tự viết** —
  đây là phần được chấm, không nhờ AI viết.
- Đề cấm nhật ký giả: không viết lại, không "làm đẹp" hội thoại.

| Mã | Người | Ngày | Công cụ | Mục đích |
|---|---|---|---|---|
| AI-001 | Long | 2026-10-27 | | Lập kế hoạch đồ án |
| AI-002 | Long | 2026-11-06 | Claude Code (Opus 5.5) | Chiến lược, repo, khung dự án, module C, thí nghiệm, nháp SP2 phần C — [chi tiết](AI-002-long-claude-code.md) |
| AI-003 | Long | 2026-11-06 → 2026-12-01 | Claude Code (Opus 5.5) | Review và merge PR, nối module, giao diện DP, đăng nhập Google/Gmail/Drive, triển khai Cloud, lịch tuần, đối chiếu đề — [chi tiết](AI-003-long-claude-code.md) |
| AI-B001 | Duy | 2026-11-08 | Antigravity (Gemini 3.8 Flash) | Toàn bộ Phase 1–7 Module B: CSDL SQLite, chuẩn hoá ngày giờ tiếng Việt, trích xuất LLM có cấu trúc, phát hiện mâu thuẫn & dời hạn, máy trạng thái duyệt task, benchmark 20 bài tập giả định, tích hợp email đã duyệt từ Module D — [chi tiết](AI-B001-duy-antigravity-code.md) |
| AI-D001 | Hoàng Minh | 2026-11-08–09 | Antigravity (Claude Sonnet 4.6 Thinking), Claude Web | Phân tích chức năng, lập kế hoạch và dựng khung pipeline Module D (WP-00, WP-01) — [chi tiết](AI-D001-minh-thiet-ke-khung-pipeline.md) |
| AI-D002 | Hoàng Minh | 2026-11-11–16 | Antigravity, Gemini | Phân loại email, ẩn danh PII, tóm tắt, quét URL/tệp đính kèm và VirusTotal (WP-02..WP-08) — [chi tiết](AI-D002-minh-phan-loai-va-bao-mat.md) |
| AI-A001 | Nam | 2026-11-07 – 2026-11-09 | Claude (Claude Sonnet 5.5) | Đánh giá Module A, định hướng và lập khung kế hoạch reader-first — [chi tiết](AI-A001-nam-claude-dinh-huong.md) |
| AI-A002 | Nam | 2026-11-09 – 2026-12-06 | Codex (GPT-6) | Sửa theo review PR (4 phiên 2026-11-09), hoàn thiện luồng D→A, đổi import PyMuPDF, chuẩn hóa và chạy benchmark Q&A — [chi tiết](AI-A002-nam-codex-module-a.md) |

## Mã commit cũ trong nhật ký (đổi ngày 07/12/2026)

Ngày 07/12/2026 nhóm viết lại lời commit trên `main` để bỏ dòng ghi công cụ AI là đồng tác giả;
nội dung mã nguồn không đổi, nhưng mã commit đổi. Nhật ký giữ nguyên văn như lúc ghi, nên các mã
commit trong nhật ký là mã cũ. Bảng dưới đối chiếu sang mã hiện tại trên GitHub.

| Mã cũ (trong nhật ký) | Mã hiện tại | Nhật ký | Nội dung commit |
|---|---|---|---|
| `862aa24` | `de1787c` | AI-002-long-claude-code.md | Thí nghiệm EDF và CP-SAT, khởi động ấm CP-SAT, nháp báo cáo phần C |
| `0223974` | `8851822` | AI-003-long-claude-code.md | feat: mỗi tài khoản Google có lịch và dữ liệu riêng; khách dùng thử vớ |
| `14309ce` | `f7bb8dd` | AI-003-long-claude-code.md | fix: chạy theo giờ Việt Nam trên máy chủ UTC (Streamlit Cloud), đổi đư |
| `1a6fced` | `d408173` | AI-003-long-claude-code.md | fix(cloud): giờ Việt Nam qua core.clock thay vì đổi múi giờ cả tiến tr |
| `25df36e` | `c555e0c` | AI-003-long-claude-code.md | feat(module-c): trang lịch lấy nhiệm vụ module B đã lưu (nối B → C) |
| `2a36e71` | `6a6a317` | AI-003-long-claude-code.md | feat(giao diện): mọi tương tác đều có con trỏ mang khối giao diện từ n |
| `36d2c74` | `2e51486` | AI-003-long-claude-code.md | fix(cloud): bật lại bộ theo dõi tệp (lớp vỏ Cloud cần nó), chỉ bỏ các  |
| `458141b` | `64f3374` | AI-003-long-claude-code.md | feat(giao diện): khung viền được con trỏ vẽ ra trước, nội dung mới đượ |
| `45ef516` | `9a8ebb6` | AI-003-long-claude-code.md | feat(hộp thư): bảng kéo thả tệp đính kèm — Gmail chưa xếp sang các thư |
| `4833492` | `905ed98` | AI-003-long-claude-code.md | feat: sao lưu lịch riêng vào Google Drive của từng người (drive.file)  |
| `497ba81` | `b185abb` | AI-003-long-claude-code.md | feat(hộp thư): bấm vào thư chờ duyệt hoặc bị chặn thì hiện ô lý do (ng |
| `59f1426` | `f09c707` | AI-003-long-claude-code.md | fix(gemini): Gemini quá tải (503) thì thử lại rồi chuyển model flash k |
| `5fd7da0` | `a0f4bcd` | AI-003-long-claude-code.md | ci: chạy CI cho mọi module, lint sạch toàn repo |
| `600233a` | `bfefec5` | AI-003-long-claude-code.md | fix(khóa Gemini): nút Lưu khóa ngay dưới ô nhập, hiện trạng thái đã lư |
| `60b7c83` | `3ed7b80` | AI-003-long-claude-code.md | feat(hỏi đáp): khung đọc kiểu Google Drive — thanh trên tối có nhãn lo |
| `61b0552` | `cee416c` | AI-003-long-claude-code.md | Bỏ dữ liệu mẫu: khách bắt đầu trống, không còn TKB mẫu, email mẫu, nút |
| `6825266` | `64f41b8` | AI-003-long-claude-code.md | feat(lập lịch): đọc thời khoá biểu từ ảnh/PDF bằng Gemini (khóa của ng |
| `697862a` | `45bac78` | AI-003-long-claude-code.md | feat(hỏi đáp): bố cục kiểu Google Drive — dải tệp đã duyệt có ảnh thu  |
| `6cb3ea4` | `c6e60ae` | AI-003-long-claude-code.md | docs: nháp SP1, SP2 mục 4–7, kịch bản demo, email demo, câu hỏi khảo s |
| `6fab86e` | `92af4eb` | AI-003-long-claude-code.md | perf: hiệu ứng con trỏ gói trong ~1,5 giây (mang vài khối đầu, phần cò |
| `7359a51` | `6f962ca` | AI-003-long-claude-code.md | feat(hộp thư): đăng nhập bằng Google (st.login + Gmail API chỉ đọc), I |
| `7fc0314` | `5be9b41` | AI-003-long-claude-code.md | brand: đổi tên app thành DP (Daily Planner), logo tờ lịch chữ DP, favi |
| `85d7513` | `f282a45` | AI-003-long-claude-code.md | feat: lịch thi gộp vào mục Thời khoá biểu & lịch thi của Lập lịch (mỗi |
| `8c6eeee` | `b680f95` | AI-003-long-claude-code.md | feat(hộp thư): duyệt từng tệp đính kèm trước khi dùng — bài tập, lịch  |
| `c182407` | `9eb9328` | AI-003-long-claude-code.md | docs: chuyển sang Free Track, cập nhật SP2 (sơ đồ, 866 test, baseline  |
| `c74dde3` | `2c726e2` | AI-003-long-claude-code.md | feat(hỏi đáp): khung đọc cao vừa màn hình, cuộn bên trong — thanh tran |
| `e425f07` | `dbf7b64` | AI-003-long-claude-code.md | fix(gemini): tự đổi sang model flash còn dùng được khi model cấu hình  |
| `eb8b2f8` | `acba1d3` | AI-003-long-claude-code.md | fix(cloud): tắt tự nạp lại module khi kéo code mới (gây KeyError: 'cor |
| `efd02de` | `2b30ef2` | AI-003-long-claude-code.md | fix(hiệu ứng): con trỏ chỉ dựng trang khi mới mở trang; tương tác sau  |
| `f31aa8a` | `f378bb7` | AI-003-long-claude-code.md | feat(lập lịch): lịch tuần sửa trực tiếp — kéo khối sang ô khác, kéo mé |
| `fd19748` | `13fe7e3` | AI-003-long-claude-code.md | Lịch tuần: kéo, đổi giờ, cho nghỉ từng buổi lên lớp; các tuần khác giữ |
| `2043d70` | `06a93e9` | AI-B001-duy-antigravity-code.md | Merge branch 'main' into 002-module-extraction: resolve .gitignore con |
