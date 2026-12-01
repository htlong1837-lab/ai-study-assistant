<img src="assets/logo.png" width="72" alt="DP"> 

# DP — Daily Planner: trợ lý AI học tập và lịch trình

Bài tập lớn môn Trí tuệ nhân tạo (Free Track — đề tài tự do, đề cương đã được giảng viên duyệt).
Bản chạy trên mạng: https://dp-daily-planner.streamlit.app. Hệ thống gom email, đề bài và giáo trình
thành lịch học có nhắc nhở, kèm hỏi đáp có trích dẫn trang. AI chỉ đề xuất, người dùng xác nhận.

**Thử nhanh** (không cần khóa API). App không còn dữ liệu mẫu: mọi thứ bạn thấy là dữ liệu của bạn.

1. `streamlit run app.py` → trang **Hôm nay** mở với màn dựng trang bằng 4 con trỏ (mỗi con trỏ là
   một module).
2. **Hộp thư** → **Đăng nhập bằng Google** (chỉ đọc thư; bật một lần theo `docs/dang-nhap-google.md`).
   Không muốn dùng Gmail thật: mở "Cách khác" → **File .eml**, tải các email tự soạn trong `data/demo/`
   (sinh lại bằng `python -m scripts.make_demo_emails`): email bài tập qua cổng, email lừa đảo bị chặn.
   Chọn từng email bài tập → **Duyệt & chuyển tiếp**. Email thứ tư kèm lịch nộp bằng Excel và yêu cầu
   bằng Word: mỗi dòng có hạn trong bảng thành một nhiệm vụ.
3. **Trích xuất bài tập** → **Bắt đầu trích xuất**: ra nhiệm vụ có hạn nộp, tiêu chí chấm lấy từ đề
   PDF đính kèm, và đề xuất dời hạn từ email thứ hai. Chấp nhận, rồi **Xác nhận vào lịch**.
4. **Lập lịch & nhắc nhở**: tải thời khoá biểu (ảnh, PDF hoặc CSV), bấm **Xếp lịch tự động**. Lịch
   tuần sửa trực tiếp: kéo khối học hoặc buổi lên lớp sang ô khác, kéo mép dưới đổi độ dài, bấm ô trống
   thêm khối học hoặc việc riêng. Đánh dấu khối đã học, đồng hồ tập trung, tải file `.ics`.
5. **Hỏi đáp tài liệu**: đề bài từ email đã có sẵn để đọc và hỏi (cần khóa Gemini để hỏi).

Tính năng nổi bật:

- **Không có khóa AI vẫn chạy trọn luồng**: module B tự chuyển sang bộ trích xuất theo luật
  (`modules/extraction/rule_extractor.py`), mọi câu trích vẫn được kiểm chứng như khi dùng LLM.
- **Đọc mọi tệp đính kèm** (`modules/qa/file_readers.py`): PDF, Word, Excel, PowerPoint, CSV, HTML,
  văn bản đọc ngay không cần AI; ảnh (chép chữ trong ảnh) và video, ghi âm (chép lời nói) đọc bằng
  Gemini khi có khóa. Tệp vẫn phải qua cổng quét an toàn của Hộp thư trước.
- **Thêm nhanh bằng tiếng Việt**: gõ “Báo cáo CSDL 23h59 thứ Sáu tuần sau, 3 giờ, gấp” ở trang Hôm
  nay hoặc Lập lịch; hệ thống đọc hạn nộp, số giờ, độ gấp, môn (hiểu cả viết tắt CSDL).
- **Trang Hôm nay**: dòng thời gian trong ngày với vạch giờ hiện tại, hạn nộp đếm ngược theo độ gấp,
  vòng tiến độ tuần, biểu đồ “Tuần này”.
- **Đánh dấu đã học** từng khối (pháo giấy khi xong cả ngày) và **đồng hồ Pomodoro** 25/50/5 phút.

| Module | Phụ trách | Thư mục | Trang |
|---|---|---|---|
| A — Hỏi đáp tài liệu qua API | Nam | `modules/qa/` | `views/qa.py` |
| B — Trích xuất yêu cầu bài tập | Trường | `modules/extraction/` | `views/extraction.py` |
| C — Lập lịch & nhắc nhở, khung giao diện | Long | `modules/scheduler/` | `views/scheduler.py` |
| D — Email & bảo mật | Hoàng Minh | `modules/email_security/` | `views/email_security.py` |

## Cài đặt và chạy

Cần Python 3.11 trở lên.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
streamlit run app.py
```

Không có khóa API thì ứng dụng vẫn chạy, các chức năng AI báo "đang tắt". Muốn bật: điền
`GEMINI_API_KEY` vào `.env` (lấy miễn phí tại Google AI Studio). Muốn thử giao diện mà không tốn
lượt gọi: đặt `LLM_PROVIDER=fake`.

Chạy kiểm thử (không cần mạng): `pytest`

### Nhắc nhở qua Telegram (tuỳ chọn)

1. Nhắn `/newbot` cho @BotFather để lấy token; nhắn @userinfobot để lấy chat id.
2. Điền `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` vào `.env`, rồi nhắn một tin bất kỳ cho bot.
3. Trên trang "Lập lịch & nhắc nhở": xếp lịch → "Gửi tin thử" để kiểm tra.
4. Gửi tự động: bấm "Lưu nhắc nhở cho lệnh gửi định kỳ", rồi cho Windows Task Scheduler chạy
   `.venv\Scripts\python -m modules.scheduler.notify` mỗi 5 phút trong thư mục repo.

Không cần Telegram vẫn có thể tải file `.ics` và nhập vào Google Calendar / lịch điện thoại.

## Module A: đọc PDF và hỏi đáp có trích dẫn

Trang QA nằm trong app chung. Chạy `streamlit run app.py`, mở **Hỏi đáp tài liệu**, chọn tệp đã qua cổng quét của Hộp thư (trang Hỏi đáp không nhận tải tệp thẳng) rồi đọc trong viewer. Bôi đen đoạn để hỏi theo ngữ cảnh; cũng có chế độ hỏi toàn tài liệu. Để gọi AI, nhập API key trực tiếp trong giao diện. PDF.js 6.4.299 được vendored trong repo, không cần CDN.

Giới hạn hiện tại: upload tối đa 50 MB/1000 trang; PDF.js viewer chuyển tối đa 30 MB; OCR và hỏi theo ảnh/crop chưa có. PDF được parse trong process riêng với timeout 60 giây. Hãy chạy [manual QA checklist](docs/module-a/manual-qa-checklist.md) trên trình duyệt thật; tình trạng hiện tại ở [Module A status](docs/module-a/status.md).

Benchmark cần gold answers được người dùng xác nhận từ PDF có quyền sử dụng:

```bash
python scripts/validate_qa_benchmark.py --dataset benchmarks/qa/dataset.template.jsonl
python scripts/run_qa_benchmark.py --pdf path/to/authorized.pdf --dataset benchmarks/qa/dataset.jsonl
```

Copy template thành `dataset.jsonl`, điền/review đủ gold answer, page và evidence trước khi chạy. PDF cùng benchmark cá nhân đã được gitignore. Công cụ lint/coverage tùy chọn: `pip install -e ".[dev]"`.

## Cấu trúc

```text
app.py              điểm vào, điều hướng 5 trang
core/contracts.py   6 hợp đồng dữ liệu giữa module + cổng chặn + quy tắc xác nhận
core/mocks.py       dữ liệu giả cho từng hợp đồng — dùng khi module bên cạnh chưa xong
core/llm_client.py  cửa gọi LLM chung: cache, đếm token, chạy được khi thiếu khóa
core/config.py      đọc .env, đường dẫn
modules/<module>/   logic của từng người (không import streamlit, để test được)
views/<module>.py   giao diện của từng người
tests/              pytest
specs/              đặc tả spec-kit theo từng tính năng
ai-log/             nhật ký sử dụng AI (SP3)
```

## Bắt đầu làm module của bạn

1. `git checkout main && git pull`, tạo nhánh `NNN-ten-tinh-nang`.
2. Mở Claude Code trong repo, chạy `/speckit-specify <mô tả>` → `/speckit-plan` →
   `/speckit-tasks` → `/speckit-implement`. Luật chung ở `.specify/memory/constitution.md`.
3. Lấy dữ liệu đầu vào từ `core.mocks` (ví dụ module C: `mocks.tasks()`), viết logic trong
   `modules/<module>/`, giao diện trong `views/<module>.py`.
4. `pytest` pass → mở pull request, nhờ một người khác review.
5. Ghi nhật ký AI vào `ai-log/` ngay sau mỗi phiên.

Không sửa `core/contracts.py` một mình: đổi hợp đồng cần cả nhóm đồng ý (constitution, III).
Không commit `.env`, dữ liệu thật, email thật.
