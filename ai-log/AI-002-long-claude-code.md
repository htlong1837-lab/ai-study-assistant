# AI-002 — Chiến lược, khung dự án, module C, thí nghiệm, nháp báo cáo phần C

| Trường thông tin | Nội dung |
|---|---|
| Mã tương tác | AI-002 |
| Người thực hiện | Long |
| Thời gian | 2026-11-06 (một phiên dài, nhiều lượt) |
| Công cụ AI | Claude Code (Claude Opus 5.5), ứng dụng desktop, có quyền chạy lệnh và sửa file trong repo |
| Mục đích | Lập chiến lược; tạo repo; khung dự án; module C (EDF, CP-SAT, nhắc nhở); thí nghiệm; nháp SP2 phần C |
| Prompt đầy đủ | Mục "Hội thoại" bên dưới (nguyên văn) |
| Phản hồi đầy đủ | File xuất gốc: `session-export-1793952087648.zip` (lưu trong Downloads của Long, đính kèm khi nộp SP3). Bên dưới chỉ tóm tắt. |
| Nhận xét, đánh giá | các plan Claude đưa ra chưa phù hợp với định hướng, phải liên tục sửa chữa và nộp lại plan để đưa ra định hướng tốt nhất cho dự án. Cũng như là tìm cá khác để hoàn thành giống như ban đầu định train AI, nhưng sau đó chi phí quá lớn không gánh đc nên phải thay thế bằng cách sử dụng gemini API key |
| Nội dung được sử dụng | Quyết định bỏ Dify (lượt 3): giữ. Phần chính của module C là CP-SAT, không cần LLM; dùng Dify thì thêm phụ thuộc mạng và phải cài Docker trên máy.<br>Khung dự án (PR #1, merge 06/11): giữ và dùng cho cả nhóm. Gồm hợp đồng dữ liệu core/contracts.py, dữ liệu giả core/mocks.py (để 4 người làm song song), cửa gọi LLM chung core/llm_client.py, bộ nguyên tắc (constitution).<br>Thuật toán lập lịch (PR #2, merge 06/11): giữ EDF làm baseline và CP-SAT làm thuật toán chính (modules/scheduler/edf.py, cpsat.py). Code còn được sửa thêm ở các phiên sau.<br>Nhắc nhở qua file .ics: giữ. Phần gửi Telegram làm trong phiên này đã bỏ ngày 01/12 (xem AI-003).<br>Thí nghiệm so sánh EDF và CP-SAT (commit 862aa24): giữ thiết kế 3 kịch bản × 10 seed và kết quả. Số liệu trong báo cáo C và SP2 lấy từ đây.<br>Nháp báo cáo phần C: giữ làm khung, các chỗ AI đánh dấu "cần kiểm chứng" đã được kiểm tra lại ngày 01/12.<br>Phần giao diện trang Lập lịch làm trong phiên này: chỉ giữ ý tưởng. Giao diện đã làm lại hoàn toàn sau đó (lịch tuần sửa trực tiếp, xem AI-003) |
| Nội dung chỉnh sửa hoặc loại bỏ | **Trong phiên (06/11):** bỏ Dify (phần chính của C là CP-SAT, không cần LLM, Dify thêm phụ thuộc mạng và Docker). Sửa 7 lỗi AI tự phát hiện (mục "Các lần AI tự phát hiện sai" bên dưới): lịch CP-SAT băm vụn → thêm khối tối thiểu 60 phút; CP-SAT chạy hết 10 giây → thêm điều kiện dừng; CP-SAT thua EDF khi quá tải → khởi động ấm bằng lời giải EDF; spec 003 hứa tái lập "giống hệt" → sửa; câu "EDF tối ưu" quá mạnh → sửa; ô khảo sát viết theo trí nhớ → thay.<br>**Sau phiên:**<br>- Nhắc nhở Telegram (gửi tin, lệnh gửi định kỳ `notify.py`, nút "Gửi tin thử"): **bỏ 01/12**, chỉ giữ file `.ics`. Lý do: cả app dùng chung một bot, không hợp nhiều người dùng; Streamlit Cloud không chạy được tác vụ định kỳ; chưa từng thử với bot thật.<br>- Dữ liệu mẫu (nhiệm vụ mẫu từ `core/mocks.py`, thời khoá biểu mẫu): **bỏ 30/11**, vì đã có dữ liệu thật từ Gmail và module B; `mocks.py` chỉ còn dùng trong kiểm thử.<br>- Cài đặt trang Lập lịch "Bắt đầu từ", "Số ngày", "Khung giờ học", thanh chọn tuần: **bỏ 30/11**. App tự xếp từ hôm nay tới hạn xa nhất, khung 7:00–22:00; muốn khác thì sửa thẳng trên lịch.<br>- Biểu đồ tuần Altair (chỉ xem): **thay 30/11** bằng lịch tuần sửa trực tiếp (kéo khối, đổi độ dài, thêm việc riêng, dời/nghỉ từng buổi học).<br>- Mục "4. Kết quả" so sánh EDF/CP-SAT: **chuyển** vào mục thu gọn "So sánh hai cách xếp".<br>- Giới hạn CP-SAT trên app: **giảm từ 10 xuống 3 giây** để người dùng không phải chờ; thí nghiệm vẫn dùng 10 giây.<br>- Trang chủ (sơ đồ luồng, số liệu email mẫu, mô tả): **thay 25/11** bằng trang Hôm nay; sơ đồ chuyển sang SP2.<br>- Tên app "Trợ lý AI học tập": **đổi 25/11** thành DP (Daily Planner).<br>- Báo cáo C: câu về EDD/Jackson **thêm nguồn**, nhận định "PuLP chậm hơn" **bỏ** vì không đo, giá Motion **kiểm tra lại** (01/12).<br>**Long ghi thêm:** bỏ các tool ngoài và cách train AI truyền thống. |
| Cách kiểm chứng | chạy pytest, mở app, đọc lại research.md, mở lại nguồn Motion/Google |
| Kết quả áp dụng | Repo `htlong1837-lab/ai-study-assistant`: PR #1 (khung), PR #2 (module C), commit `862aa24` (thí nghiệm) và commit tiếp theo (khảo sát, khung SP2) |

## Hội thoại (prompt nguyên văn, phản hồi tóm tắt; phản hồi đầy đủ ở file xuất gốc)

*Bảng chỉ gồm các prompt Long gõ trong khung chat Claude Code. Không gồm các prompt Long dùng trong VS Code
và phần code Long tự sửa trong VS Code.*

| Lượt | Prompt của Long | Phản hồi của AI (tóm tắt) chỉ để xây sườn cơ bản và được chỉnh sửa sâu trong vs code|
|---|---|---|
| 1 | "hiện tại t đang phải làm bài giữa kì nnay, đọc plan, đưa ra chiến lược giúp t hoàn thiện phần của Long + sườn dự án( phần chính là lịch trình), sử dụng repo speckit. và defy để làm. đưa plan thứ m định làm ra để t duyệt trc khi bắt tay vào việc" (kèm đề PDF và kế hoạch DOCX) | Đọc đề và kế hoạch; đề xuất 4 giai đoạn; hiểu "defy" là Dify |
| 2 | "giai đoạn 0: cái này nếu cài trên máy lạ cx phải tự làm à" | spec-kit không cần trên máy khác; Dify tự host thì máy nào cũng phải cài → đề xuất Dify Cloud + dự phòng |
| 3 | "có nên cho dify vào k" | Khuyên **không**: phần chính của C là CP-SAT không cần LLM; Dify đi ngược quyết định bỏ Docker, thêm phụ thuộc mạng |
| 4 | "ok bỏ, tọ luôn repo cho t đi, acc đã cấp sẵn r" | Tạo repo private bằng spec-kit, push commit đầu |
| 5 | "cho t cái đường dẫn để add vào github desktop nào" | Đường dẫn thư mục và URL clone |
| 6 | "Làm Giai đoạn 1" | Constitution v1.0.0, spec 001, hợp đồng dữ liệu, mock, LLM client, 5 trang, 40 test |
| 7 | "Push và mở PR" | PR #1 |
| 8 | "cái pull đấy accept như nào" | Hướng dẫn merge trên web |
| 9 | "ok bắt đầu xây dự án xem nào" | Spec 002; EDF, CP-SAT, nhắc nhở, lịch tuần; 75 test |
| 10 | "Push và mở PR" | PR #2 |
| 11 | "ok tiếp đã merge" | Spec 003; thí nghiệm 3 kịch bản × 10 seed; nháp báo cáo phần C |
| 12 | "pussh thawnrg leen main ddi" | Gộp fast-forward vào main, push (không qua PR) |
| 13 | "ok tieeps" | Khảo sát Google Calendar/Motion có nguồn; khung SP2; file nhật ký này |

## Các lần AI tự phát hiện sai và sửa trong phiên (dữ kiện để Long đánh giá)

1. **Lịch CP-SAT bị băm vụn.** Bản đầu tối ưu đúng mục tiêu (đỉnh tải 1 giờ/ngày) nhưng ra 37 khối,
   phần lớn 30 phút. Phát hiện khi mở app xem lịch → thêm ràng buộc khối tối thiểu 60 phút.
2. **CP-SAT luôn chạy hết 10 giây.** Đo khoảng cách tới cận dưới, thấy chỉ chênh ở số khối → thêm
   điều kiện dừng `absolute_gap_limit`.
3. **CP-SAT thua EDF ở kịch bản quá tải** khi giới hạn 5 giây (35,5 so với 20 giờ thiếu), kết quả
   dao động giữa các lần chạy. Thử 20–60 giây thấy do hết giờ → thêm khởi động ấm bằng lời giải EDF.
   Thí nghiệm chính thức vẫn còn 1/10 seed CP-SAT thua (đã ghi trong báo cáo).
4. **Spec 003 hứa kết quả tái lập "giống hệt"** — sai với các ca CP-SAT hết giờ; đã sửa spec.
5. **Câu về định lý Jackson** viết quá mạnh ("EDF tối ưu") → sửa thành "tối thiểu hoá độ trễ lớn
   nhất trong trường hợp đơn giản"; đã kiểm chứng ngày 01/12 (xem mục dưới).
6. **Bảng khảo sát** có ô "Google Calendar có giao diện tiếng Việt" viết theo trí nhớ, không có
   nguồn → đã thay.
7. **Lỗi khi phát triển:** sau khi sửa code, kết quả cũ trong Streamlit dùng lớp `TaskStatus` cũ nên
   trang báo "chưa có nhiệm vụ nào được xác nhận" → thêm kiểm tra bỏ kết quả cũ.

## Các điểm cần kiểm chứng từ phiên này (cập nhật 01/12)

- Nguồn gốc quy tắc EDD (Jackson 1955): **đã kiểm chứng**, trích *Elements of Scheduling*
  (Lenstra, Shmoys và cs., arXiv:2001.06005) trong báo cáo C.
- Nhận định "PuLP/CBC chậm hơn CP-SAT": **đã bỏ** khỏi báo cáo vì nhóm không đo.
- Trang giá Motion: **đã mở lại** ngày 01/12, giá 19 và 29 USD, không còn dòng "This plan is not available".
- Gửi Telegram với bot thật: **không còn cần**, Telegram đã bỏ ngày 01/12 (AI-003).
- Nhập `.ics` vào Google Calendar: **chưa thử**.
