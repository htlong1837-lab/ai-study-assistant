# SP2 — Báo cáo sản phẩm: DP (Daily Planner), trợ lý AI học tập và lịch trình

*Bài tập lớn học phần Trí tuệ nhân tạo, **Free Track** (đề tài tự do, đề cương đã được giảng viên
duyệt). Báo cáo trình bày bài toán, phương pháp và kết quả thực hiện. Đề tài là một ứng dụng nên báo
cáo theo khung "Báo cáo sản phẩm" của Application Track. Chi tiết từng module nằm trong các báo cáo
thành phần: [A-hoi-dap.md](A-hoi-dap.md), [B-trich-xuat.md](B-trich-xuat.md),
[C-lap-lich.md](C-lap-lich.md), [D-email-bao-mat.md](D-email-bao-mat.md).*

| | |
|---|---|
| Bản chạy trên mạng | https://dp-daily-planner.streamlit.app |
| Mã nguồn | Repo `ai-study-assistant`, nhánh `main` |
| Hướng dẫn cài đặt, sử dụng | `README.md` (tóm tắt ở Phụ lục A) |
| Kịch bản demo | `docs/demo-kich-ban.md` (tóm tắt ở Phụ lục B) |
| Nhật ký sử dụng AI (SP3) | Thư mục `ai-log/` |
| Báo cáo sự cần thiết (SP1) | [SP1-phan-tich-su-can-thiet.md](SP1-phan-tich-su-can-thiet.md) |

**Phân công**

| Thành viên | Phụ trách |
|---|---|
| Long | Module C (lập lịch và nhắc nhở), lên kế hoạch, khung giao diện, nối các module, ghép báo cáo, kiểm thử |
| Nam | Module A (hỏi đáp tài liệu), lên kế hoạch |
| Duy | Module B (trích xuất yêu cầu bài tập), kiểm thử |
| Hoàng Minh | Module D (email và bảo mật), kiểm thử |

---

## 1. Tổng quan hệ thống và các chức năng

### 1.1. Bài toán

Sinh viên nhận thông tin bài tập qua nhiều kênh: email giảng viên, file đề bài, giáo trình, thời khoá
biểu, lịch thi. Hạn nộp viết bằng tiếng Việt tự nhiên ("23h59 thứ Sáu tuần sau") và có thể bị dời qua
một email khác. Sinh viên phải tự gom, tự nhớ hạn và tự sắp thời gian học. Email cũng là kênh tấn
công phổ biến: thư giả mạo trường, link rút gọn, tệp đính kèm độc.

**DP** gom các nguồn này thành một luồng: **email → kiểm tra an toàn → trích nhiệm vụ và hạn nộp →
người dùng xác nhận → lịch tự học có nhắc nhở**, kèm hỏi đáp tài liệu có trích dẫn trang. Nguyên tắc
xuyên suốt: **AI chỉ đề xuất, người dùng quyết định.**

### 1.2. Bốn module

| Module | Chức năng | Kỹ thuật AI chính |
|---|---|---|
| **D — Email & bảo mật** | Đọc Gmail hoặc file `.eml`; phân loại thư; quét link và tệp đính kèm; chặn thư độc; tóm tắt thư | TF-IDF + hồi quy logistic; LLM zero-shot; heuristic + VirusTotal |
| **B — Trích xuất bài tập** | Từ email và đề bài, trích tên việc, môn, hạn nộp, tiêu chí chấm, kèm câu trích nguồn; phát hiện mâu thuẫn giữa các nguồn | LLM trích xuất có cấu trúc + luật chuẩn hoá ngày giờ tiếng Việt |
| **C — Lập lịch & nhắc nhở** | Xếp khối tự học quanh thời khoá biểu và lịch thi; nhắc qua file `.ics` | Thoả mãn ràng buộc có tối ưu (CP-SAT), so với EDF |
| **A — Hỏi đáp tài liệu** | Đọc tài liệu đã qua cổng D ngay trong app; dịch vụ hỏi đáp trả lời kèm trích dẫn trang đã kiểm chứng (đo bằng benchmark Gemini 30 câu); hỏi cả tài liệu qua nút Ask Gemini của Chrome | LLM (Gemini) + kiểm chứng trích dẫn nguyên văn |

### 1.3. Các trang của ứng dụng

Người dùng đăng nhập bằng tài khoản Google; mỗi tài khoản có dữ liệu riêng, sao lưu vào Google Drive
của chính họ. Chưa đăng nhập thì dùng ở chế độ khách, dữ liệu không được lưu. Ứng dụng không có dữ
liệu mẫu: mọi thứ trên màn hình là dữ liệu của người dùng.

| Trang | Người dùng thấy và làm gì |
|---|---|
| **Hôm nay** | Dòng thời gian trong ngày (giờ lên lớp, khối học, việc riêng) có vạch giờ hiện tại; hạn nộp đếm ngược theo độ gấp; tiến độ tuần; thêm nhanh một việc bằng một câu tiếng Việt ("Báo cáo CSDL 23h59 thứ Sáu tuần sau, 3 giờ, gấp"); đánh dấu khối đã học; đồng hồ Pomodoro |
| **Hộp thư (D)** | Đăng nhập Google để đọc Gmail (chỉ đọc) hoặc tải file `.eml`. Mỗi thư có nhãn, tóm tắt, trạng thái an toàn. Bấm vào thư bị chặn hoặc chờ duyệt để xem lý do (người gửi, đường dẫn, tệp, bộ phân loại). Tệp đính kèm an toàn được kéo vào thư mục Bài tập, Lịch thi, Thời khoá biểu hoặc Tài liệu học |
| **Trích xuất bài tập (B)** | Từ thư đã duyệt và tệp trong thư mục Bài tập, đề xuất nhiệm vụ: tên, môn, hạn nộp, tiêu chí chấm, kèm câu trích nguồn; cảnh báo khi email và đề bài lệch hạn; người dùng chấp nhận, sửa hoặc bỏ từng đề xuất |
| **Lập lịch & nhắc nhở (C)** | Tích nhiệm vụ cần xếp; tải thời khoá biểu bằng ảnh, PDF hoặc CSV (Gemini đọc ảnh, người dùng sửa trước khi lưu); xếp lịch bằng EDF hoặc CP-SAT, có bảng so sánh hai cách; **lịch tuần sửa trực tiếp** (kéo khối học và buổi lên lớp, kéo mép đổi độ dài, thêm việc riêng, cho nghỉ một buổi); tải `.ics` để điện thoại nhắc |
| **Hỏi đáp tài liệu (A)** | Trình đọc kiểu Google Drive (dải tệp có ảnh thu nhỏ, cột ảnh trang, thanh trang); kéo thanh dọc giữa hai khung để mở rộng khung tài liệu; hỏi cả tài liệu bằng nút Ask Gemini của Chrome; các đoạn hội thoại đã lưu vẫn xem và hỏi tiếp được; tải hội thoại dạng Markdown |

**Trang Hôm nay**

![Trang Hôm nay: dòng thời gian trong ngày, hạn nộp sắp tới, thêm nhanh bằng tiếng Việt](img/hom-nay-tong-quan.png)

*Hình 1. Trang Hôm nay — lời chào theo giờ, các ô tổng quan (đang theo, chờ duyệt, khối học tuần, email chặn), dòng thời gian trong ngày với vạch giờ hiện tại và ô "Thêm nhanh".*

![Trang Hôm nay: biểu đồ giờ học trong tuần](img/hom-nay-tuan-nay.png)

*Hình 2. Cùng trang Hôm nay, kéo xuống: biểu đồ "Tuần này" tách giờ tự học và giờ lên lớp theo từng ngày. Thanh bên trái là năm trang của ứng dụng và tài khoản Google đang đăng nhập.*

**Trang Lập lịch & nhắc nhở**

![Trang Lập lịch: bảng nhiệm vụ chờ xác nhận và tải thời khoá biểu](img/lap-lich-nhiem-vu.png)

*Hình 3. Mục 1–2 của trang Lập lịch: bảng nhiệm vụ lấy từ trang Trích xuất (cột "Xác nhận", môn, hạn nộp, độ ưu tiên, nguồn email), và ô tải thời khoá biểu bằng ảnh, PDF hoặc CSV.*

![Trang Lập lịch: lịch tuần sửa trực tiếp](img/lap-lich-tuan.png)

*Hình 4. Lịch tuần sửa trực tiếp: các buổi lên lớp và khối học hiển thị theo giờ; buổi đã kéo sang ngày/giờ khác có nhãn "đã dời"; cảnh báo nhiệm vụ đã quá hạn; kéo khối để dời, kéo mép để đổi độ dài, bấm ô trống để thêm.*

![Trang Lập lịch: đánh dấu đã học và đồng hồ Pomodoro](img/lap-lich-pomodoro.png)

*Hình 5. Cuối trang Lập lịch: mục "Hôm nay đã học" và đồng hồ tập trung Pomodoro (25/50 phút, nghỉ 5). Góc dưới thanh bên ghi thời điểm sao lưu vào Google Drive.*

## 2. Kiến trúc và thiết kế hệ thống

### 2.1. Kiến trúc tổng thể

- **Một ứng dụng Streamlit** (`app.py`), mỗi module một trang trong `views/`. Logic nằm trong
  `modules/<module>/` và không import Streamlit, nên kiểm thử được độc lập với giao diện.
- **Cửa gọi LLM chung** `core/llm_client.py`: cache, đếm token, chạy được khi thiếu khóa. Gemini quá tải
  (503) thì thử lại rồi chuyển sang model khác cùng dòng; hết lượt (429) của một model cũng chuyển model.
- **Dữ liệu theo tài khoản** (`core/workspace.py`): mỗi tài khoản một thư mục riêng gồm SQLite (nhiệm
  vụ), thời khoá biểu, trạng thái duyệt thư, lịch đã sửa. Sao lưu vào Google Drive của người dùng với
  quyền `drive.file` (app chỉ thấy tệp do chính nó tạo).
- **Triển khai** trên Streamlit Community Cloud. Máy chủ chạy giờ UTC nên mọi mốc thời gian đi qua
  `core/clock.py` (giờ Việt Nam).

![Luồng dữ liệu từ Gmail/.eml qua module D, A, B, C tới nhắc nhở](img/so-do-luong.png)

*Hình 6. Luồng dữ liệu. Ba ô lục giác là ba điểm người dùng quyết định; AI chỉ đề xuất.*

### 2.2. Hợp đồng dữ liệu giữa các module

Các module chỉ trao đổi qua các dataclass trong `core/contracts.py`. Trong giai đoạn phát triển, mỗi
loại có dữ liệu giả (`core/mocks.py`) để bốn người làm song song; bản cuối của ứng dụng không dùng dữ
liệu giả, `core/mocks.py` chỉ còn dùng trong kiểm thử.

| Từ → Đến | Dữ liệu | Trường chính |
|---|---|---|
| D → B | `ClassifiedEmail` | id, người gửi, tiêu đề, nội dung, nhãn, tóm tắt, tệp đính kèm, trạng thái an toàn |
| D → A | `SafeAttachment` | đường dẫn, SHA-256, email gốc |
| A → B | `ParsedDocument` | mã tài liệu, danh sách trang (số trang, văn bản) |
| B → C | `Task` | tên, môn, hạn nộp, số giờ, ưu tiên, nguồn, độ tin cậy, trạng thái |
| C → người dùng | `StudyBlock`, `Reminder` | nhiệm vụ, giờ bắt đầu/kết thúc; thời điểm, kênh, nội dung |

Cùng file này chứa **cổng chặn** (thư `MALICIOUS` không được chuyển đi) và **quy tắc xác nhận** (hàm
`schedulable`: chỉ nhiệm vụ `confirmed` mới được xếp lịch). Đổi hợp đồng phải được cả nhóm đồng ý.

### 2.3. Nguyên tắc thiết kế

Năm nguyên tắc được chốt trước khi viết code (`.specify/memory/constitution.md`):

1. **AI chỉ đề xuất, người dùng quyết định.** Mọi kết quả AI mang trạng thái "đề xuất" kèm nguồn.
2. **Chặn tại cổng.** Nội dung độc không bao giờ đến A hoặc B.
3. **Hợp đồng chung, module độc lập.**
4. **Đo được.** Mỗi chức năng AI có chỉ số và phương pháp cơ sở để so sánh.
5. **Chạy được trên máy lạ, không cần khóa API** cho luồng chính.

## 3. Phương pháp, mô hình và công nghệ AI

| Module | Phương pháp chọn | Phương pháp cơ sở / so sánh | Lý do chọn |
|---|---|---|---|
| D | TF-IDF (n-gram từ và ký tự) + hồi quy logistic; LLM zero-shot là tuỳ chọn (chưa đo bằng LLM thật); heuristic URL/tệp + VirusTotal | Kiểm định chéo 5 phần (TF-IDF); bộ ca tự tạo cho URL và tệp | Chạy offline, nhanh, tái lập được; không cần khóa API |
| B | LLM trích xuất có cấu trúc + luật chuẩn hoá ngày giờ tiếng Việt (hybrid) | Regex/heuristic; PhoBERT-NER (không chọn) | LLM hiểu cách viết đa dạng; luật bảo đảm ngày giờ tính đúng |
| C | Thoả mãn ràng buộc có tối ưu bằng CP-SAT (OR-Tools) | EDF tham lam | Bảo đảm ràng buộc cứng, tối ưu nhiều mục tiêu |
| A | LLM (Gemini) đọc tài liệu theo trang, trả lời kèm trích dẫn; kiểm chứng trích dẫn nguyên văn | Chatbot không có tài liệu; tự dựng RAG | Tài liệu một môn vừa ngữ cảnh mô hình; kiểm chứng chặn trích dẫn bịa |

### 3.1. D — Phân loại email và phát hiện nội dung độc

- **Phân loại** thư vào 6 nhãn: bài tập, thông báo, lịch học, lừa đảo, spam, khác. Mặc định dùng TF-IDF
  kết hợp n-gram từ (1–2) và n-gram ký tự, đưa vào hồi quy logistic (scikit-learn). Đặt
  `EMAIL_CLASSIFIER=llm` thì dùng LLM zero-shot; LLM lỗi thì quay về TF-IDF.
- **Quét an toàn** chạy trước khi phân loại: heuristic offline cho URL (link rút gọn, chữ hiển thị khác
  địa chỉ thật, tên miền giả) và tệp (đuôi kép, tệp thực thi đội lốt PDF, Office có macro); người gửi
  giả mạo, Reply-To khác người gửi. Mục còn nghi ngờ được tra VirusTotal v3: URL đã chuẩn hoá, tệp chỉ
  tra theo SHA-256, không tải nội dung lên. Có cache SQLite, tối đa 4 lượt tra mỗi thư; hết hạn mức thì
  bỏ qua chứ không treo giao diện.
- **Gộp trạng thái** `SAFE < SUSPICIOUS < MALICIOUS`: LLM chỉ ảnh hưởng nhãn và tóm tắt, không hạ được
  trạng thái do bộ quét đặt. Kết quả "sạch" từ VirusTotal cũng không hạ tín hiệu heuristic.
- **Bảo vệ dữ liệu cá nhân:** trước khi gửi nội dung cho LLM, `redact_pii` che email, số điện thoại và
  mã số sinh viên. Tóm tắt chỉ chạy cho thư học tập `SAFE`, dài tối đa 150 ký tự.

![Trang Hộp thư chặn một thư độc hại đọc từ Gmail và nêu lý do](img/hop-thu-chan-doc-hai.png)

*Hình 7. Chặn tại cổng, đọc từ Gmail thật: một thư thử bị gắn nhãn **độc** (MALICIOUS) và phishing, trạng
thái "chặn". Trang nêu ba lý do độc lập — link `bit.ly` rút gọn che địa chỉ thật, tệp đính kèm tên `.pdf`
nhưng mang magic byte của file thực thi, và bộ phân loại TF-IDF cho là phishing (độ tin cậy 52%). Thư này
không được chuyển sang A hoặc B.*

### 3.2. B — Trích xuất bài tập

Luồng lai: **văn bản → LLM trích cấu trúc → luật chuẩn hoá ngày giờ → bộ kiểm tra mâu thuẫn → đề xuất
nhiệm vụ.**

- **LLM trích xuất có cấu trúc:** đầu ra theo schema Pydantic (tên bài, môn, hạn nộp *nguyên văn*, kênh
  nộp, tiêu chí chấm). Mỗi trường phải kèm câu trích có thật trong nguồn; câu trích không tìm thấy thì
  trường đó bị loại. Tài liệu dài chỉ đưa các trang có từ khoá bài tập vào ngữ cảnh.
- **Chuẩn hoá ngày giờ tiếng Việt** bằng luật: từ cụm nguyên văn ("23h59 thứ Sáu tuần sau", "trước 12h
  trưa chủ nhật") ra thời điểm cụ thể, neo theo ngày nhận thư. LLM không tự tính ngày, vì đây là chỗ LLM
  hay sai và luật thì kiểm tra được.
- **Phát hiện mâu thuẫn:** so hạn nộp và kênh nộp giữa email và đề bài; email đến sau thường là thông
  báo dời hạn, nên hệ thống đề xuất cập nhật nhưng người dùng quyết định.
- **Không có khóa API:** tự chuyển sang bộ trích xuất theo luật (`modules/extraction/rule_extractor.py`),
  câu trích vẫn được kiểm chứng như khi dùng LLM.

![Trang Trích xuất cảnh báo mâu thuẫn nguồn, chặn xác nhận tới khi người dùng chọn nguồn](img/trich-xuat-mau-thuan.jpg)

*Hình 8. Phát hiện mâu thuẫn trên trang Trích xuất: hai nguồn ghi hạn nộp lệch nhau (Dùng A: 23:59
08/12/2026 so với Dùng B: 23:59 09/12/2026), hệ thống nêu cảnh báo và đưa hai nút "Dùng A / Dùng B" để
người dùng chọn. Mỗi nhiệm vụ kèm mức tin cậy, câu trích dẫn nguồn nguyên văn và nút sửa trước khi duyệt.
Cổng xác nhận chặn đưa vào lịch tới khi mâu thuẫn được giải quyết ("Không thể xác nhận: Task còn 1 mâu
thuẫn chưa giải quyết") — AI chỉ gợi ý, người dùng mới là người quyết định.*

### 3.3. C — Lập lịch

Thời gian chia thành ô 30 phút trong khung 7:00–22:00, bỏ ô trùng giờ lên lớp, giờ thi và ô đã trôi qua.
Ràng buộc cứng: không trùng giờ, xong trước hạn nộp, tối đa 4 giờ học mỗi ngày, mỗi khối tối thiểu 60
phút.

- **EDF (baseline):** sắp theo hạn sớm nhất, lấy ô rảnh sớm nhất. Trên một máy không có ràng buộc phụ,
  quy tắc này tối thiểu hoá độ trễ lớn nhất (Lenstra và cs., 2020), nên là baseline mạnh và dễ giải thích.
- **CP-SAT (đề xuất):** biến nhị phân `x[t,s]` gán ô cho nhiệm vụ, biến thiếu giờ `short_t`, tải đỉnh
  `peak`, biến mở khối `y[t,s]`. Mục tiêu theo thứ bậc:

  ```
  min 10 000 · Σ w_t · short_t  +  100 · peak  +  Σ y[t,s]
  ```

  tức là đủ giờ cho việc ưu tiên cao ≫ tải đều giữa các ngày ≫ ít khối. Lời giải EDF được dùng làm
  điểm xuất phát (warm start). Trong ứng dụng, bộ giải giới hạn 3 giây.

Nhóm cân nhắc và không chọn quy hoạch nguyên (PuLP/CBC), giải thuật di truyền và nhờ LLM xếp lịch,
vì không bảo đảm ràng buộc cứng hoặc phải tự mã hoá nhiều hơn (chi tiết mục C.2.4).

### 3.4. A — Hỏi đáp tài liệu

- Tài liệu được đọc theo trang (PyMuPDF cho PDF; Word, Excel, PowerPoint, CSV, HTML, văn bản đọc không
  cần AI; ảnh, video, ghi âm được Gemini chép chữ khi có khóa). PDF được phân tích trong tiến trình riêng
  có giới hạn thời gian.
- Dịch vụ hỏi đáp (`QAService`) nhận câu hỏi kèm đoạn văn và các trang liên quan; Gemini trả lời dạng
  JSON kèm danh sách trích dẫn (số trang, câu nguyên văn). Phần này được đánh giá bằng benchmark 30 câu
  (mục 6.2). Hộp hỏi nhanh khi bôi đen (Giải thích, Dịch, Định nghĩa…) đã bỏ khỏi giao diện ngày 07/12
  sau góp ý dùng thử, cho giao diện gọn.
- **Kiểm chứng trích dẫn:** mỗi câu trích phải tìm thấy nguyên văn (sau chuẩn hoá khoảng trắng, dấu)
  trong đúng trang. Trích dẫn không có thật thì cả câu trả lời bị từ chối thay vì hiển thị.
- Hỏi về cả tài liệu: hướng dẫn dùng nút Ask Gemini có sẵn trong Chrome, vì gọi API cho cả tài liệu chậm
  và tốn hạn mức (quyết định ngày 29/11, `docs/module-a/decisions.md`).

![Trang Hỏi đáp: trình đọc PDF với cột ảnh trang, đoạn được chọn và panel Ask Gemini của Chrome](img/hoi-dap-doc-pdf.png)

*Hình 9. Trang Hỏi đáp tài liệu: trình đọc PDF kiểu Google Drive với cột ảnh trang bên trái; người dùng
bôi đen một đoạn ("Lượng tiền đủ lớn") rồi hỏi bằng nút Ask Gemini
có sẵn trong Chrome (panel bên phải) — Gemini đọc đúng tài liệu đang mở và trả lời.*

### 3.5. Dùng Gemini ở các chỗ khác

Ngoài A và B, Gemini còn đọc ảnh/PDF thời khoá biểu và lịch thi thành bảng (người dùng sửa trước khi
lưu). Model mặc định là `gemini-3.5-flash`; benchmark của A dùng `gemini-3.5-flash-lite`.

## 4. Cách thức tích hợp AI vào hệ thống

**Nối giữa các module** (hoàn thành 20–22/11):

- **D → B:** người dùng duyệt thư ở Hộp thư → `publish_to_modules` ghi thư vào phiên làm việc → trang
  Trích xuất đọc qua `modules/extraction/intake.py`. Thư nghi ngờ chỉ đi tiếp khi người dùng đã duyệt
  (`allow_suspicious=True`); thư độc bị chặn hai lần, ở D (`publish_to_modules`) và ở B (`ensure_safe`).
- **D → A:** tệp đính kèm an toàn đi cùng đường đó. Trang Hỏi đáp đọc lại tệp và kiểm tra SHA-256 khớp
  với giá trị D ghi lúc quét rồi mới mở; tệp bị sửa sau khi quét thì bị từ chối. Tệp kéo thẳng từ máy
  vào Hỏi đáp cũng phải qua bộ quét của D.
- **B → C:** nhiệm vụ B lưu trong SQLite được đổi sang `contracts.Task` (`modules/scheduler/source.py`);
  chỉ nhiệm vụ đã xác nhận được xếp lịch. Nhiệm vụ thiếu hoặc sai hạn nộp hiện cảnh báo, không làm hỏng
  trang.
- **C → người dùng:** lịch đề xuất hiện trên lịch tuần; người dùng sửa trực tiếp, lịch đã sửa được lưu
  theo tài khoản và trang Hôm nay dùng lịch này. Nhắc nhở xuất ra file iCalendar `.ics` (nhắc trước khối
  học và trước hạn nộp) để nhập vào Google Calendar hoặc lịch điện thoại; điện thoại tự báo, app không
  cần chạy nền.

**Ba điểm người dùng quyết định:** duyệt thư nghi ngờ (D), xác nhận nhiệm vụ (B), chọn việc cần xếp và
sửa lịch (C).

**Khi AI không có hoặc lỗi:** thiếu khóa thì B dùng bộ trích xuất theo luật, D dùng TF-IDF, C không cần
LLM; chỉ phần hỏi đáp của A và đọc ảnh thời khoá biểu là tắt. Đặt `LLM_PROVIDER=fake` để thử giao diện
mà không tốn lượt gọi.

## 5. Quy trình triển khai và kết quả đạt được

**Đặc tả trước, code sau (spec-kit).** Bắt đầu bằng bộ nguyên tắc dự án (mục 2.3), rồi mỗi phần có một
thư mục đặc tả trong `specs/`: `001-project-skeleton`, `002-scheduler`, `003-scheduler-experiments`,
`004-assignment-extraction`, `005-document-qna`. Mỗi đặc tả đi qua các bước specify → plan → tasks →
implement. Module D lập kế hoạch theo các gói việc WP-00 đến WP-08 (`docs/module-d/plan_module_d.md`).

**Làm song song nhờ hợp đồng dữ liệu.** Khung dự án (06/11) chốt trước `core/contracts.py` và dữ liệu
giả, nên bốn người làm module của mình mà không chờ nhau; khi module phía trước xong thì thay dữ liệu
giả bằng dữ liệu thật.

**Git, review và CI.** Mỗi người làm trên nhánh riêng, mở pull request vào `main`, có người review rồi
mới merge. GitHub Actions chạy `ruff` và `pytest` toàn repo với ngưỡng độ phủ 80% cho mọi thay đổi.
CI bắt được lỗi chỉ xuất hiện trên Linux, ví dụ lọc tên tệp đính kèm kiểu `..\..\evil.exe`.

**Lộ trình 5 tuần**

| Tuần | Mục tiêu | Kết quả |
|---|---|---|
| 1 (đến 06/11) | Repo, hợp đồng dữ liệu, mẫu nhật ký AI | Đạt |
| 2 (đến 09/11) | Mỗi module chạy trên dữ liệu giả, có trang | C, A đạt; D có lõi đúng hạn, trang còn tạm; B vào `main` trễ 2 ngày |
| 3 (đến 16/11) | Nối luồng email → lịch | Trễ, nối xong 20–22/11 |
| 4 | Số liệu đánh giá, cài được trên máy khác | A (Gemini thật), C (thí nghiệm) có số; B, D đo trên dữ liệu tự tạo |
| 5 (23/11–01/12) | Hoàn thiện cho người dùng thật | Đăng nhập Google, đọc Gmail, dữ liệu riêng theo tài khoản, sao lưu Drive, triển khai Streamlit Cloud, lịch tuần sửa trực tiếp, bỏ dữ liệu mẫu |

**Kết quả đạt được**

- Ứng dụng 5 trang chạy tại https://dp-daily-planner.streamlit.app và trên máy không có khóa API.
- Luồng D → B → C và D → A đã nối, có kiểm thử đầu–cuối.
- 869 kiểm thử tự động đều đạt (07/12/2026).
- So với phạm vi trong SP1, nhóm làm thêm: đọc Gmail trực tiếp, dữ liệu theo tài khoản, lịch tuần sửa
  trực tiếp, đọc nhiều loại tệp đính kèm. Phần còn thiếu so với kế hoạch: đánh giá B và D trên email thật,
  đo cấu hình LLM của B (mục 6.2).

## 6. Kiểm thử, đánh giá và phân tích kết quả

### 6.1. Kiểm thử tự động

`pytest` chạy không cần mạng (LLM giả; mạng bị chặn trong test của D). Số liệu ngày 01/12/2026:

| Phần | Số test | Nội dung chính |
|---|---:|---|
| D — Email & bảo mật | 441 | Đọc `.eml`, Gmail (giả lập), lọc tên tệp, cổng chặn, quét URL/tệp, VirusTotal (giả lập), chuyển giao sang A/B, trang |
| A — Hỏi đáp | 135 | Kiểm chứng trích dẫn, đọc JSON từ LLM, trình đọc PDF, đọc các loại tệp, benchmark |
| B — Trích xuất | 117 | Chuẩn hoá ngày giờ tiếng Việt, kiểm chứng câu trích, so khớp, mâu thuẫn, luồng xác nhận, nhận thư từ D |
| C — Lập lịch | 67 | Ràng buộc, EDF, CP-SAT (không tệ hơn EDF), nhắc nhở `.ics`, nhận task từ B, lịch thi, lịch sửa tay, dời/nghỉ buổi học |
| Khung và phần chung | 107 | Hợp đồng dữ liệu, LLM client và Gemini dự phòng, khóa API, tài khoản và dữ liệu riêng, sao lưu Drive, 5 trang mở không lỗi, không lộ khóa |
| **Tổng** | **867** | CI đặt ngưỡng độ phủ 80%; lần đo gần nhất có ghi lại là 85% (22/11) |

![Một lần chạy CI trên nhánh main thành công](img/ci-xanh-main.png)

*Hình 10. Một lần chạy CI (GitHub Actions, `qa-ci.yml`) trên nhánh `main`: job `test` chạy `ruff` và toàn
bộ `pytest`, trạng thái Success. Mỗi lần đẩy code hoặc mở pull request đều kích hoạt lần chạy như vậy.*

### 6.2. Đánh giá các chức năng AI

| Module | Dữ liệu | Kết quả chính | Mức tin cậy |
|---|---|---|---|
| A | 30 câu hỏi trên 1 giáo trình, **Gemini thật** (`gemini-3.5-flash-lite`, 19/11) | Trúng trang 90,9% (câu toàn tài liệu) và 95,8% (câu theo đoạn); từ chối đúng 6/6 câu không có đáp án; 1/30 câu bị từ chối vì trích dẫn không có trong tài liệu; độ trễ p50 4,5–7,9 s, p95 tới 79 s | Bộ đáp án chuẩn chưa được người rà soát hết |
| B | 20 email tự soạn (`eval/gold`) | Baseline regex: F1 theo trường (macro) 56,3%; đúng hạn nộp 60% (50% khi bỏ mốc neo ngày nhận thư); phát hiện mâu thuẫn F1 0%; 0,2 ms/mẫu. Cấu hình LLM chưa đo | Dữ liệu tự soạn; mới có baseline |
| C | Dữ liệu tổng hợp, 3 kịch bản × 10 seed | Xem bảng dưới | Dữ liệu tổng hợp, lặp 10 lần |
| D | 60 email mô phỏng (10/nhãn) | TF-IDF Macro-F1 0,50 (kiểm định chéo 5 phần); quét URL và tệp: Precision/Recall 1,0 trên bộ ca tự tạo; phishing Precision 0,25 / Recall 0,30 | Dữ liệu mô phỏng; số đo LLM zero-shot chạy bằng LLM giả nên không dùng được |

**Thí nghiệm lập lịch (C), trung bình 10 seed:**

| Chỉ số | Nhẹ: EDF | Nhẹ: CP-SAT | Vừa: EDF | Vừa: CP-SAT | Quá tải: EDF | Quá tải: CP-SAT |
|---|---|---|---|---|---|---|
| Vi phạm ràng buộc | 0 | 0 | 0 | 0 | 0 | 0 |
| Giờ thiếu có trọng số | 0 | 0 | 0 | 0 | 24,1 | **16,5** |
| Giờ thiếu việc ưu tiên cao | 0 | 0 | 0 | 0 | 2,7 | **0,65** |
| Nhiệm vụ kịp hạn (%) | 100 | 100 | 100 | 100 | **79,5** | 72,2 |
| Đỉnh tải (giờ/ngày) | 4,0 | **1,0** | 4,0 | **2,15** | 4,0 | 4,0 |
| Khối < 60 phút | 2,4 | **0** | 4,6 | **0** | 5,8 | **0** |
| Thời gian chạy (s) | < 0,01 | 1,6 | < 0,01 | 6,0 | 0,01 | 8,5 |

![Biểu đồ so sánh các chỉ số của EDF và CP-SAT theo ba kịch bản](img/c-so-sanh-chi-so.png)

*Hình 11. So sánh EDF và CP-SAT trên các chỉ số chính theo ba mức tải.*

![Biểu đồ giờ thiếu có trọng số theo tỉ lệ tải](img/c-thieu-gio-theo-tai.png)

*Hình 12. Giờ thiếu có trọng số theo tỉ lệ tải: hai cách bằng nhau khi còn đủ thời gian, CP-SAT thấp hơn khi quá tải.*

**Phân tích**

- **A và C có số liệu đáng tin nhất:** A chạy với LLM thật; C lặp 10 lần và có phương pháp cơ sở.
- **A:** bước kiểm chứng trích dẫn hoạt động đúng thiết kế. Một câu Gemini đưa ra trích dẫn không có
  trong tài liệu đã bị chặn thay vì hiển thị cho người dùng; cả 6 câu không có đáp án đều được từ chối.
  Đổi lại, độ trễ p95 cao (33–79 s) do phụ thuộc API.
- **C:** khi đủ thời gian, CP-SAT trải việc đều hơn hẳn (đỉnh tải 4 → 1–2,15 giờ/ngày) và không có
  khối vụn. Khi quá tải, CP-SAT giảm giờ thiếu có trọng số khoảng 32% và gần như không để thiếu việc ưu
  tiên cao, nhưng tỉ lệ *số việc* kịp hạn thấp hơn EDF (72,2% so với 79,5%), vì mục tiêu tính theo giờ
  có trọng số. Đây là đánh đổi có chủ ý, đã nêu trong báo cáo C.
- **B:** baseline regex chỉ đúng hạn nộp 60% và không phát hiện được mâu thuẫn nào. Điều này cho thấy
  chỗ cần AI (hiểu câu, so hai nguồn), nhưng nhóm chưa có số đo cấu hình LLM để chứng minh mức cải thiện.
- **D:** phân loại phishing chỉ bằng văn bản yếu (recall 0,30). Hệ thống bù bằng bộ quét URL/tệp (chạy
  trước và không bị LLM hạ trạng thái) và bước người dùng duyệt thư nghi ngờ.
- B và D mới đo trên dữ liệu nhóm tự tạo, nên số liệu chỉ cho thấy hệ thống chạy đúng thiết kế, chưa nói
  được chất lượng trên email thật.

### 6.3. Kiểm thử đầu–cuối và chạy thử

Có test tự động đi trọn đường: D `publish_to_modules` → B `process_email` (thiếu cờ duyệt thì B chặn, có
cờ thì cho qua); B lưu task → C chỉ xếp task đã xác nhận; D chuyển tệp → A kiểm tra SHA-256.

Các lần chạy thử trên ứng dụng:

| Ngày | Nơi chạy | Đã thử | Kết quả |
|---|---|---|---|
| 22/11 | Máy cá nhân | 3 email tự soạn qua D | Hai thư bài tập: *bài tập / an toàn*; thư lừa đảo: *lừa đảo / độc hại*, tệp bị chặn |
| 25/11 | Máy cá nhân, không khóa API | Bước 1–6 và 9 của kịch bản demo | Chạy trọn; B dùng bộ trích xuất theo luật |
| 29/11 | Máy cá nhân | Bấm vào thư lừa đảo trong Hộp thư | Hiện lý do chặn (đường dẫn, tệp, bộ phân loại) |
| 30/11 | Máy cá nhân và Cloud | Lịch tuần: kéo khối sang ngày khác, thêm việc riêng, kéo mép đổi độ dài, "Xếp lại tự động" | Đúng; lịch giữ nguyên sau khi trang chạy lại |
| 01/12 | Máy cá nhân | Dời một buổi lên lớp, cho nghỉ, học lại; xem tuần sau | Chỉ buổi đó đổi; tuần sau vẫn theo thời khoá biểu |
| 06–07/12 | Cloud, Gmail thật của thành viên nhóm | Duy và Trường dùng thử luồng Hộp thư → Trích xuất → Lập lịch | Báo 3 lỗi: hai thư gửi cùng một tệp thì chỉ thư đầu nhận tệp; đề xuất dời hạn khi hạn không đổi ("29/11 → 29/11"); thư đã trích xuất vẫn nằm ở ô đầu vào và bị trích lại. Cả 3 đã sửa, có test hồi quy |

## 7. Hạn chế và hướng phát triển

### 7.1. Hạn chế

- **Thiếu đánh giá trên dữ liệu thật** ở B và D; B chưa có số đo cấu hình LLM. Email thật chứa thông
  tin cá nhân nên cần thu thập có đồng ý và ẩn danh.
- **Phụ thuộc LLM thương mại** (Gemini) cho A, B và đọc ảnh: cần khóa API, có độ trễ, kết quả thay đổi
  theo phiên bản mô hình.
- **Phát hiện phishing yếu** khi chỉ dựa vào văn bản; VirusTotal cần khóa và giới hạn lượt gọi.
- **Không có OCR cho PDF scan** ở trang Hỏi đáp (ảnh thì Gemini chép chữ được khi có khóa).
- **Đăng nhập Google ở chế độ Testing:** chỉ các Gmail trong danh sách người thử (tối đa 100) đăng nhập
  được, và Google hiện cảnh báo "ứng dụng chưa được xác minh" vì quyền đọc Gmail là quyền hạn chế. Mở
  cho mọi người dùng cần Google xét duyệt.
- **Chưa đọc Outlook:** Outlook cá nhân đã bỏ đăng nhập IMAP bằng mật khẩu ứng dụng; email Outlook phải
  tải `.eml` hoặc chuyển tiếp sang Gmail.
- **Lập lịch:** trọng số mục tiêu do nhóm tự đặt; khi lịch đã sửa tay, nhiệm vụ mới không tự được xếp
  vào, phải bấm "Xếp lại tự động" (bỏ các khối đã sửa, giữ việc riêng và buổi học đã dời).

### 7.2. Hướng phát triển

- Thu thập bộ email thật có đồng ý để đánh giá B và D; thử thêm bộ dữ liệu phishing công khai cho D;
  đo cấu hình LLM và hybrid của B.
- Đồng bộ hai chiều với Google Calendar; nhắc qua Telegram hoặc Zalo theo từng tài khoản (bản đầu có
  Telegram nhưng đã bỏ vì dùng chung một bot và cần tác vụ chạy nền); đọc Outlook qua Microsoft Graph.
- Tự dựng RAG hoặc dùng mô hình chạy cục bộ để giảm phụ thuộc API; fine-tune PhoBERT cho trích xuất.
- Xếp thêm nhiệm vụ mới vào lịch đã sửa tay mà không xoá các khối người dùng đã kéo; xếp lại theo tiến
  độ thật (khối bị bỏ lỡ).

---

## Phụ lục A. Cài đặt và sử dụng

Cần Python 3.11 trở lên.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
streamlit run app.py
```

- Không có khóa API ứng dụng vẫn chạy; muốn bật AI thì điền `GEMINI_API_KEY` vào `.env` (lấy miễn phí ở
  Google AI Studio). `VIRUSTOTAL_API_KEY` là tuỳ chọn.
- Đăng nhập Google: bật một lần theo `docs/dang-nhap-google.md`.
- Thư mẫu để thử: `python -m scripts.make_demo_emails` tạo các file `data/demo/*.eml` (thư bài tập, thư
  dời hạn, thư lừa đảo, thư kèm lịch nộp bằng Excel).
- Chạy kiểm thử: `pytest`.
- Thí nghiệm lập lịch: kết quả trong `experiments/results/`; benchmark hỏi đáp: `scripts/run_qa_benchmark.py`;
  đánh giá trích xuất: `python -m eval.run_eval`.

**Sử dụng:** Hộp thư → đăng nhập hoặc tải `.eml` → duyệt và chuyển tiếp thư bài tập → Trích xuất bài
tập → xác nhận nhiệm vụ → Lập lịch → tải thời khoá biểu, xếp lịch, sửa trên lịch tuần → tải `.ics`.

## Phụ lục B. Kịch bản demo (khoảng 10 phút)

| # | Trang | Nội dung trình diễn |
|---|---|---|
| 1 | Hôm nay | Giới thiệu bài toán và luồng (Hình 6) |
| 2–3 | Hộp thư | Tải 3 thư mẫu: hai thư bài tập an toàn, thư lừa đảo bị chặn (link `bit.ly`, tệp `.pdf` thực ra là `.exe`); duyệt và chuyển tiếp thư bài tập |
| 4–5 | Trích xuất | Đề xuất nhiệm vụ kèm câu trích; thư dời hạn tạo đề xuất cập nhật; người dùng xác nhận |
| 6–8 | Hỏi đáp | Mở đề bài từ thư; đọc trong app, kéo rộng khung tài liệu, hỏi bằng Ask Gemini của Chrome; nêu kết quả benchmark (trích dẫn được kiểm chứng, từ chối đúng 6/6 câu không có đáp án) |
| 9 | Lập lịch | Tải thời khoá biểu, xếp lịch, so sánh EDF và CP-SAT; kéo khối, dời buổi học |
| 10 | Lập lịch | Tải `.ics` và nhập vào lịch điện thoại |
| 11 | — | Hạn chế và hướng phát triển |

Kịch bản đầy đủ và cách xử lý sự cố: `docs/demo-kich-ban.md`.

## Tài liệu tham khảo

- Lenstra, J. K., Shmoys, D. B., và cs. (2020). *Elements of Scheduling*. arXiv:2001.06005.
- Google OR-Tools — CP-SAT Solver. https://developers.google.com/optimization/cp/cp_solver
- Pedregosa, F. và cs. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2825–2830.
- Google AI for Developers — Gemini API. https://ai.google.dev/gemini-api/docs
- VirusTotal API v3. https://docs.virustotal.com/reference/overview
- Steel, P. (2007). The nature of procrastination. *Psychological Bulletin*, 133(1), 65–94.
- Khảo sát giải pháp hiện có (Moodle, Todoist, Google Calendar, Motion): SP1 mục 3, B.6, C.6.
