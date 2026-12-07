# Kịch bản demo (khoảng 10 phút)

*Nháp do Claude soạn ngày 22/11. Tổng duyệt ít nhất 1 lần trên máy dùng để báo cáo, và 1 lần trên một
máy khác cài từ đầu theo README.*

## Chuẩn bị (trước buổi demo)

```bash
git pull origin main
pip install -r requirements.txt
python -m scripts.make_demo_emails
```

1. Dùng tài khoản Google sạch (hoặc chế độ khách) để dữ liệu cũ không lẫn vào buổi demo.
2. `.env`: có `GEMINI_API_KEY` thì B trích bằng LLM và trang Hỏi đáp trả lời được; không có khóa thì
   B tự dùng bộ trích xuất theo luật (vẫn ra nhiệm vụ cho email tự soạn), chỉ phần hỏi đáp không chạy.
   Có `VIRUSTOTAL_API_KEY` thì D tra thêm VirusTotal, không có vẫn chạy.
3. `streamlit run app.py`. Chuẩn bị sẵn file `data/demo/*.eml` (4 email tự soạn) và
   `data/sample/thoi_khoa_bieu.csv`.
4. Mở trước trang chủ; tắt thông báo máy.

## Các bước

Đã chạy thử trọn bước 1–6 và 9 trên app ngày 25/11, không có khóa API (B dùng bộ trích xuất theo luật). Bước 2 chạy thử với D (22/11): `01`, `02` ra *bài tập / an toàn*; `03` ra *lừa đảo / độc hại*, tệp bị chặn, link `bit.ly` nghi ngờ. Các bước 3–10 là kỳ vọng theo code, phải kiểm tra trong buổi tổng duyệt (bước 4–8 cần Gemini thật).

| # | Người nói | Trang | Thao tác | Điều cần thấy (kỳ vọng) | Ý cần nói |
|---|---|---|---|---|---|
| 1 | Long | Hôm nay | Giới thiệu luồng (sơ đồ ở SP2 mục 2.1, chiếu kèm) | Trang Hôm nay dựng bằng hiệu ứng con trỏ; sơ đồ D → B → C, D → A | Vấn đề: bài tập phân tán, hạn tiếng Việt, email độc. AI chỉ đề xuất |
| 2 | Minh | Hộp thư | Bấm "Đăng nhập bằng Google" (nếu đã bật), hoặc mở "Cách khác", tải các file `data/demo/*.eml` ở ô "File .eml" | `01` và `02`: nhãn bài tập, an toàn. `03`: lừa đảo, **độc hại** — link `bit.ly` nghi ngờ, tệp `.pdf` thật ra là `.exe` | Cổng chặn: email độc không bao giờ sang A/B; tệp chỉ tra VirusTotal bằng SHA-256, không tải lên |
| 3 | Minh | Hộp thư | Bấm "Duyệt & chuyển tiếp" cho `01` và `02`; ở khung "📎 Tệp đính kèm", kéo `de_bai_BTL2.pdf` vào thư mục **📝 Bài tập** | Báo đã chuyển; `03` không có nút chuyển, tệp của nó bị khoá; tệp đã xếp hiện ở thư mục Bài tập | Người dùng quyết định chuyển tiếp và quyết định tệp nào dùng vào việc gì |
| 4 | Duy | Trích xuất | Thấy 2 email từ D; bấm "Bắt đầu trích xuất" | Đề xuất "Bài tập lớn số 2", hạn 05/12 kèm câu trích; email dời hạn tạo **đề xuất cập nhật** hạn 12/12 | Chuẩn hoá ngày giờ tiếng Việt; câu trích phải có thật trong email; phát hiện thay đổi |
| 5 | Duy | Trích xuất | Chấp nhận đề xuất dời hạn, xác nhận nhiệm vụ | Nhiệm vụ chuyển sang "đã xác nhận" | AI chỉ đề xuất — người dùng xác nhận |
| 6 | Nam | Hỏi đáp | Chọn `de_bai_BTL2.pdf` (đã xếp vào Bài tập ở bước 3) | Báo "đã qua cổng Module D"; trình đọc PDF | Chỉ nhận tệp đã quét, kiểm tra SHA-256 |
| 7 | Nam | Hỏi đáp | Kéo thanh dọc giữa hai khung cho khung tài liệu rộng ra; bấm **Ask Gemini** của Chrome, hỏi "Tiêu chí chấm gồm những gì?" | Trang PDF vẽ lại theo khung mới; Gemini của Chrome trả lời dựa trên tài liệu đang mở | Đọc tài liệu ngay trong app, không phải tải về |
| 8 | Nam | — | Nói kết quả benchmark của module A (không chạy trực tiếp) | — | Benchmark Gemini thật: trích dẫn trang được kiểm chứng; câu không có trong đề thì từ chối đúng 6/6 |
| 9 | Long | Lập lịch | Thấy nhiệm vụ của B đã tích; tải `data/sample/thoi_khoa_bieu.csv`; chọn "So sánh cả hai", bấm "Xếp lịch tự động" | Lịch tuần quanh giờ lên lớp; mục "So sánh hai cách xếp" có bảng EDF / CP-SAT | Thí nghiệm 3 kịch bản × 10 seed |
| 9b | Long | Lập lịch | Kéo một khối học sang ngày khác; kéo một buổi lên lớp sang buổi chiều; bấm vào buổi học → "Nghỉ buổi này" | Lịch lưu ngay; buổi đã dời có chữ "đã dời"; tuần sau vẫn theo thời khoá biểu | AI đề xuất, người dùng sửa thẳng trên lịch |
| 10 | Long | Lập lịch | Tải file `.ics` | File lịch nhập được vào Google Calendar | Nhắc nhở qua file `.ics`: điện thoại tự báo, app không cần chạy nền |
| 11 | Long | — | Kết | — | Hạn chế: dữ liệu đánh giá B, D chưa phải email thật; hướng phát triển |

## Nếu có sự cố

- **Không có mạng/khóa API:** không cần đổi gì; B tự dùng bộ trích xuất theo luật. Nếu vẫn không ra
  nhiệm vụ, dùng ô **Thêm nhanh** ở trang Lập lịch ("Báo cáo CSDL 23h59 thứ Sáu tuần sau, 3 giờ, gấp").
- **Gemini chậm:** câu hỏi ở bước 7 có thể mất vài chục giây, nói trong lúc chờ.
- **Lỗi trang:** `pytest tests/test_pages.py` trước buổi demo để chắc 5 trang mở được.

## Sau tổng duyệt

Ghi lại vào mục 6.3 của SP2: các bước đã chạy được, thời gian, lỗi gặp và cách xử lý.
