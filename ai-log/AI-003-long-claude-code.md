# AI-003 — Điều phối nhóm, tích hợp, giao diện DP, triển khai Cloud, lịch tuần

| Trường thông tin | Nội dung |
|---|---|
| Mã tương tác | AI-003 |
| Người thực hiện | Long |
| Thời gian | 06/11/2026 15:04 → 01/12/2026 (cùng một phiên Claude Code với AI-002, lượt 14–146; giờ Việt Nam) |
| Công cụ AI | Claude Code (Claude Opus 5.5), ứng dụng desktop, có quyền chạy lệnh, sửa file, dùng trình duyệt tích hợp |
| Mục đích | Review và merge PR của nhóm; nối các module; làm lại giao diện cho người dùng phổ thông; đăng nhập Google, Gmail, Drive; đưa app lên Streamlit Cloud; lịch tuần sửa trực tiếp; đối chiếu đề |
| Prompt đầy đủ | Mục "Prompt nguyên văn" bên dưới (đủ 133 lượt, theo thứ tự; lượt 105 là log máy chủ dán vào, chỉ giữ đoạn đầu) |
| Phản hồi đầy đủ | File xuất gốc của phiên (đính kèm khi nộp SP3, không đưa lên repo). Bên dưới chỉ tóm tắt theo giai đoạn, kèm commit để đối chiếu |
| Nhận xét, đánh giá | Chưa đọc tốt lắm, tóm tắt sai nhiều, đọc sai, phải tự đọc lại và điều hướng plan theo cách phù hợp nhất với khả năng của nhóm để hoàn thiện dự án |
| Nội dung được sử dụng | **Điều phối nhóm:** giữ các bảng review PR và file góp ý gửi từng người (09–15/11); các lần AI sửa lỗi nhỏ rồi merge PR #3–#7, #11–#16; CI chạy cho mọi module (`5fd7da0`).<br>**Nối module:** giữ đường nối B → C (`25df36e`), trang Lập lịch đọc nhiệm vụ B đã lưu.<br>**Giao diện cho người dùng phổ thông:** giữ việc bỏ tên người phụ trách, mã module và mô tả kỹ thuật khỏi app; thanh bên phẳng; tên DP và logo (`7fc0314`).<br>**Đăng nhập và dữ liệu riêng:** giữ đăng nhập Google + Gmail chỉ đọc (`7359a51`), mỗi tài khoản có dữ liệu riêng và sao lưu Google Drive (`0223974`, `4833492`). IMAP giữ lại ở mục "Cách khác".<br>**Đưa lên Streamlit Cloud:** giữ cách sửa giờ Việt Nam qua `core.clock` (`1a6fced`) và cách nạp code mới không làm treo app (`36d2c74`).<br>**Gemini:** giữ đọc thời khoá biểu từ ảnh/PDF (`6825266`), chỗ lưu khóa Gemini (`600233a`), tự đổi model khi model bị ngừng hoặc quá tải (`e425f07`, `59f1426`).<br>**Hộp thư:** giữ bước duyệt từng tệp đính kèm (`8c6eeee`), bảng kéo thả tệp vào thư mục Bài tập / Lịch thi / Thời khoá biểu / Tài liệu (`45ef516`), ô lý do cho thư bị chặn hoặc chờ duyệt (`497ba81`).<br>**Hỏi đáp:** giữ bố cục kiểu Google Drive và thanh trang luôn trong tầm nhìn (`697862a`, `c74dde3`).<br>**Lập lịch:** giữ lịch thi gộp vào trang Lập lịch (`85d7513`), lịch tuần sửa trực tiếp (`f31aa8a`), kéo/dời/cho nghỉ từng buổi lên lớp (`fd19748`).<br>**Hiệu ứng con trỏ:** giữ, nhưng chỉ chạy khi mới mở trang và gói trong khoảng 1,5 giây (`efd02de`, `6fab86e`).<br>**Báo cáo:** giữ việc chuyển sang Free Track, số liệu kiểm thử mới, baseline B, phần kiểm chứng báo cáo C (`c182407`). |
| Nội dung chỉnh sửa hoặc loại bỏ | **Long bắt AI làm lại trong phiên** (số là lượt prompt):<br>- Giao diện còn tên người phụ trách, mã module, mô tả kỹ thuật (68–70) → bỏ; phải nhắc lại yêu cầu tham khảo Structured.<br>- Hộp thư làm bằng IMAP mật khẩu ứng dụng (71–74) → quá khó với người dùng phổ thông, đổi sang đăng nhập Google.<br>- Giờ trên Cloud lệch 7 tiếng (98–99) → lần sửa đầu đổi múi giờ cả tiến trình làm hỏng Cloud, phải sửa lần hai bằng `core.clock`.<br>- App treo sau khi cập nhật (102–111) → bỏ cơ chế tự nạp lại module gây `KeyError: 'core'`, làm lại cách nạp code mới.<br>- Hiệu ứng con trỏ: khung viền hiện trước khi kéo vào (115), hai con trỏ đầu bị giật (133), trang tải gần 30 giây (134), con trỏ chạy lại mỗi lần kéo thanh trượt (140) → sửa từng lỗi.<br>- Luồng Hộp thư chưa đúng kế hoạch (121) → thêm bước người dùng xếp tệp vào thư mục bằng kéo thả.<br>- Lập lịch không đúng ý tưởng (142) → bỏ các ô Bắt đầu từ, Số ngày, Khung giờ học và biểu đồ tuần Altair, làm lại thành lịch tuần sửa trực tiếp; khối giờ lên lớp vẫn bị khoá (144) → cho kéo từng buổi.<br>**Bỏ hẳn trong phiên:** dữ liệu mẫu (30/11, đã có dữ liệu thật); nhắc nhở Telegram (01/12, dùng chung một bot, Cloud không chạy được tác vụ định kỳ, chưa từng thử bot thật), chỉ giữ `.ics`; trang chủ có sơ đồ luồng (25/11, thay bằng trang Hôm nay). |
| Cách kiểm chứng | sau khi thấy câu trả lời của AI, chạy pytest; mở app, thực hành trực tiếp... mọi bước thực nghiệm để kiểm tra xem những gì AI đưa ra có chạy theo đúng lý thuyết ban đầu không. Đăng nhập gmail khác và thử trên máy khác. Thêm vào đó, cân nhắc điều kiện thực tế, nhu cầu người dùng xem nó đã đáp ứng đủ chưa và sửa lại. Đọc PR, chạy test trước khi merge. |
| Kết quả áp dụng | Ứng dụng DP trên https://dp-daily-planner.streamlit.app; repo nhánh `main` (01/12/2026) |

## Tóm tắt theo giai đoạn

| Lượt | Ngày | Việc | AI đã làm (tóm tắt, có commit để kiểm tra) |
|---|---|---|---|
| 14–17 | 06/11 | Kết thúc phiên đầu (tiếp nối AI-002) | Tóm tắt phần C đã xong và việc còn lại; soạn file tổng kết những gì đã làm. |
| 18–42 | 09–11/11 | Review PR của nhóm, sửa lỗi, cập nhật tiến độ | Đọc PR #3–#7 của các module, lập bảng review và file góp ý cho từng người; sửa lỗi nhỏ rồi merge (vd chặn tên tệp kiểu `..\..\evil.exe`, khai báo thư viện thiếu); soạn tin nhắn giao việc; cập nhật tiến độ lên CoReach; mở rộng CI chạy cho mọi module (commit `5fd7da0`). |
| 43–56 | 15/11 | Tổng hợp thay đổi, giao phần còn thiếu | Tóm tắt thay đổi từ lần trước, cập nhật CoReach, soạn plan giao phần còn thiếu cho các thành viên; trả lời câu hỏi về khảo sát SP1 (khảo sát phải hỏi người thật, AI không điền số). |
| 57–65 | 20–22/11 | Nối luồng B → C, đối chiếu đề, merge | Nối trang Lập lịch với nhiệm vụ module B đã lưu (`25df36e`), sửa lỗi và ghi file gửi Duy; đọc lại đề để đánh giá tiến độ; merge PR #11–#15; nháp SP1, SP2 mục 4–7, kịch bản demo (`6cb3ea4`). |
| 66–113 | 25/11 | Giao diện người dùng phổ thông, đăng nhập Google, đưa lên Cloud | Bỏ tên người phụ trách và mô tả kỹ thuật khỏi giao diện; thanh bên kiểu Structured; đặt tên DP và vẽ logo (`7fc0314`); đăng nhập bằng Google + Gmail API chỉ đọc thay cho IMAP (`7359a51`); dữ liệu riêng theo tài khoản và sao lưu Google Drive (`0223974`, `4833492`); hướng dẫn tạo OAuth client (Long tự điền khóa, AI không xem khóa); sửa giờ UTC trên Cloud (`14309ce`, `1a6fced`); sửa app treo khi máy chủ nạp code mới (`eb8b2f8`, `36d2c74`); đọc thời khoá biểu từ ảnh/PDF bằng Gemini và chỗ lưu khóa Gemini (`6825266`, `600233a`). |
| 114–129 | 26–28/11 | Hiệu ứng con trỏ, duyệt tệp đính kèm, luồng Hộp thư | Hiệu ứng con trỏ mang khối giao diện vào và vẽ khung trước (`2a36e71`, `458141b`); duyệt từng tệp đính kèm trước khi dùng (`8c6eeee`); bảng kéo thả tệp từ Gmail vào thư mục, trang đích nhận tệp (`45ef516`); bố cục Hỏi đáp kiểu Google Drive (`697862a`, `60b7c83`); lịch thi gộp vào Lập lịch (`85d7513`). |
| 130–144 | 29/11–01/12 | Review PR #16, tốc độ, sửa theo phản hồi, lịch tuần | Tóm tắt và merge PR #16 của Minh; giải thích nhãn nghi ngờ của email trường (do danh sách tên miền tin cậy); rút ngắn hiệu ứng (`6fab86e`); thanh trang Hỏi đáp luôn trong tầm nhìn (`c74dde3`); con trỏ chỉ chạy khi mới mở trang (`efd02de`); ô lý do cho thư chờ duyệt/bị chặn (`497ba81`); lịch tuần sửa trực tiếp (`f31aa8a`); bỏ dữ liệu mẫu (`61b0552`); kéo/dời/cho nghỉ từng buổi lên lớp (`fd19748`). |
| 145–146 | 01/12 | Đối chiếu đề mục 1.3 (Free Track), soạn phần thiếu | Đối chiếu repo với yêu cầu Free Track; cập nhật báo cáo sang Free Track, số liệu kiểm thử mới, đo baseline B, kiểm chứng các chỗ đánh dấu trong báo cáo C, tạo nhật ký này. |

## Những lần phải làm lại (Long phát hiện, AI sửa)

Ghi lại để Long tự đánh giá; số trong ngoặc là lượt prompt.

1. **Giao diện còn mang dấu đồ án** (68–70): tên người phụ trách, mã module, mô tả kỹ thuật hiện trong app → bỏ;
   Long phải nhắc lại yêu cầu tham khảo giao diện Structured.
2. **Hộp thư phải đăng nhập thật** (71–74): AI làm IMAP bằng mật khẩu ứng dụng trước, Long cho là quá khó với
   người dùng phổ thông → chuyển sang đăng nhập Google.
3. **Giờ trên Cloud lệch 7 tiếng** (98–99): máy chủ chạy UTC; lần sửa đầu đổi múi giờ cả tiến trình làm hỏng
   trình quản lý của Streamlit Cloud, phải sửa lần hai bằng `core.clock`.
4. **App treo sau khi cập nhật** (102–111): cơ chế tự nạp lại module gây `KeyError: 'core'`; phải tắt, rồi làm
   lại cách nạp code mới có khoá.
5. **Hiệu ứng con trỏ**: khung viền hiện trước khi con trỏ kéo vào (115); hai con trỏ đầu bị giật (133); trang
   tải gần 30 giây (134); con trỏ chạy lại mỗi lần kéo thanh trượt (140); nhãn tên con trỏ ló vào mép màn hình.
6. **Luồng Hộp thư chưa đúng kế hoạch** (121): tệp phải được người dùng xếp sang Bài tập / Hỏi đáp trước khi
   dùng → làm bảng kéo thả.
7. **Lập lịch không đúng ý tưởng** (142): AI làm các ô Số ngày, Bắt đầu từ, Khung giờ học; Long cần sửa thẳng
   trên ô lịch → làm lại thành lịch tuần sửa trực tiếp. Sau đó khối giờ lên lớp vẫn bị khoá (144) → cho kéo
   từng buổi.

Ngoài các lần trên, Long tự sửa trực tiếp trong VS Code một số phần phụ (không qua AI).

## Prompt nguyên văn

Giữ nguyên chính tả gốc. Ngày giờ theo giờ Việt Nam.

| Lượt | Thời gian | Prompt |
|---|---|---|
| 14 | 06/11 15:04 | thế là xong phần của long r đúng ko |
| 15 | 06/11 15:32 | là tiến trình hiện tại đến đâu r |
| 16 | 06/11 15:55 | cho t 1 file md nhũng gì đã làm xem nào |
| 17 | 06/11 15:59 | Không, để riêng |
| 18 | 09/11 08:54 | đọc các pull rq, đưua ra 1 bảng review đánh giá sơ bộ t xem nào |
| 19 | 09/11 09:01 | tóm tắt các ý này lại thành 1 file md để gửi cho từng thành viên tiếp nhận + sửa chữa |
| 20 | 09/11 09:03 | hạn sửa hết ngyà 10/11 |
| 21 | 09/11 09:04 | duy = trường đấy, bỏ các phần nhận xét liên quan vấn đề này |
| 22 | 09/11 13:43 | đọc pr mới của minh xem ồn chưa |
| 23 | 09/11 13:48 | Sửa và push main |
| 24 | 09/11 14:36 | đã chạy các lệnh |
| 25 | 09/11 14:54 | tự sửa rồi merge luôn |
| 26 | 10/11 10:10 | thế đưa 1 câu chat cho minh hoàn thiện đi |
| 27 | 10/11 10:32 | ko cần chue ngữ, chỉ cần viêc jpphải làm |
| 28 | 10/11 10:48 | đọc pr mới nhất của nam |
| 29 | 10/11 11:04 | Viết tin cho Nam |
| 30 | 10/11 11:04 | tự sửa đc ko, tự sửa đc thì tự sửa đi |
| 31 | 10/11 11:13 | cập nhật tiến độ hiện tại cảu toàn dự án |
| 32 | 11/11 07:13 | up cái dự án + phần công việc + mức độ hoàn thành của team lên coreachAI cho t |
| 33 | 11/11 07:15 | https://coreach.ai/app/reaches/09ff2f8d-00dd-462a-919c-68509831a9b0/tasks |
| 34 | 11/11 07:17 | Đã đăng nhập |
| 35 | 11/11 07:20 | Tạo đủ 9 task |
| 36 | 11/11 07:29 | đọc pr mới nhất của modul B |
| 37 | 11/11 07:33 | Sửa rồi merge |
| 38 | 11/11 07:36 | Cập nhật cả hai |
| 39 | 11/11 07:43 | tới giờ dự án còn thiếu những gì |
| 40 | 11/11 21:00 | đọc 2PR mới |
| 41 | 11/11 21:08 | Sửa rồi merge cả hai |
| 42 | 11/11 22:29 | Mở rộng CI |
| 43 | 15/11 17:05 | đọc các PR mới nhất, xem các change kể từ lần cuối, tóm tắt lạii đưa đây |
| 44 | 15/11 17:07 | Đưa lại và sửa |
| 45 | 15/11 17:15 | đưa tiến độ đây |
| 46 | 15/11 17:16 | Cập nhật CoReach |
| 47 | 15/11 17:17 | Đã đăng nhập |
| 48 | 15/11 17:19 | Đã đăng nhập lại |
| 49 | 15/11 17:23 | đưua plan đây cho bọn kia làm nốt, yêu cầu là hoàn thành toàn bộ phần còn thiếu để merge |
| 50 | 15/11 17:26 | bỏ hạn đi |
| 51 | 15/11 17:26 | đưa file md ra |
| 52 | 15/11 17:27 | bỏ long đi, phần long m ph tự làm |
| 53 | 15/11 17:28 | thế tại sao % thấp thế nhỉ |
| 54 | 15/11 17:29 | file plan đã xong để đẩy lên 100% hết chưa |
| 55 | 15/11 17:30 | Bổ sung vào file |
| 56 | 15/11 18:46 | •	Đề bài: khảo sát nhu cầu sinh viên (Google Form, từ 30 người), tổng hợp SP1 <br>•	Khảo sát giải pháp hiện có (LMS của trường, Todoist) Phải đi hỏi thật à |
| 57 | 20/11 17:39 | check xem các ae có thiếu gì ko trong bản mới nhất |
| 58 | 20/11 17:42 | Merge cả hai |
| 59 | 20/11 17:56 | Nối B → C |
| 60 | 20/11 18:05 | fix luôn đi, ghi phần đã fix sang file md để t gửi duy cx đc |
| 61 | 20/11 18:11 | @"C:\Users\Neo 16\Downloads\AI_Midterm_Project (7).pdf"<br>đọc lại file này, xem dự án đến đâu r |
| 62 | 20/11 18:12 | chậm cái gì nhỉ |
| 63 | 20/11 18:37 | xem các pr mới, coi merge đc chx |
| 64 | 22/11 16:57 | đọc lại bản mới nhất xem đã đủ chưa |
| 65 | 22/11 17:01 | Gộp rồi merge |
| 66 | 25/11 00:27 | tạm bỏ qua đoạn này, gộp lại chạy thử đc chưua |
| 67 | 25/11 07:02 | k chạy trên steam lit nữa à |
| 68 | 25/11 07:05 | m thật sự thấy đây alf app chuyên khiệp khi để thẳng người phụ trách + nhiêpmj vụ phải làm vào trong app??? |
| 69 | 25/11 07:16 | bỏ hết mấy cái phần mô tả đi |
| 70 | 25/11 07:19 | bỏ tỏng quan và luồng xử lý đi, xếp toàn boọ công cụ lên thanh dọc, t bảo m tham khảo cái trang structured hôm qua m bị ngu à ???? |
| 71 | 25/11 07:25 | email và bảo mật nhưng có đăng nhập đâu mà email với cả bảo mật nhỉ |
| 72 | 25/11 07:26 | kể cả quét email thì đăng nhập cho nó quét thì vẫn hơn mà ? |
| 73 | 25/11 07:34 | tất cả chức năng trông web đều cần đc xây bằng chuột |
| 74 | 25/11 07:38 | máy chủ imap quá phiền phức để ng dùng phổ thông sử dụng, toói ưu cho người ít biết công nghệ cũng dùng đc, thế nên cho đăng nhập thnăgr bằng google như các web mạng hay dùng ấy |
| 75 | 25/11 07:48 | này thì người mới đăng nhập lâu nnay à |
| 76 | 25/11 07:50 | đặt tên app thành DP(daily planner), tự thiết kế logo |
| 77 | 25/11 08:06 | nnay đủ chưa |
| 78 | 25/11 08:11 | bật cái cần t điền client id ra |
| 79 | 25/11 08:12 | điền vào app là điền vào đâu |
| 80 | 25/11 08:12 | client secret ở đâu |
| 81 | 25/11 08:21 | này là điện email của mình à |
| 82 | 25/11 08:22 | check xem xong chưa |
| 83 | 25/11 08:22 | gmail khác toàn bị nnay |
| 84 | 25/11 08:23 | ko publish đc |
| 85 | 25/11 08:25 | hướng publish, t tượng dự án t có sẵn trên github rồi, hay phải publish chứ ko đc private à |
| 86 | 25/11 08:29 | link trang chủ là gì |
| 87 | 25/11 08:30 | điền xong r |
| 88 | 25/11 08:31 | bị gì này |
| 89 | 25/11 08:32 | đăng nhập xong nnay |
| 90 | 25/11 08:34 | nó bảo ko cho xem gmail, bắt đăng xuất, đăng nhập vào và bật cho xem gmail |
| 91 | 25/11 08:44 | tạm rồi, cái app hiện tại đang hiện lịch chung cho mọi người hay lịch tùy biến cho mỗi người truy cập? |
| 92 | 25/11 08:45 | Làm lịch riêng |
| 93 | 25/11 08:53 | máy khác đang bị ko mở đc |
| 94 | 25/11 08:54 | t muón máy khác truy cập bình thường chỉ cần đúng theo kế hoạch |
| 95 | 25/11 08:59 | ok xóa |
| 96 | 25/11 09:01 | data access ở đâu |
| 97 | 25/11 09:05 | t quên dán toml rồi |
| 98 | 25/11 09:09 | xong rồi, giừo đang chạy giừo mỹ à, vn đnag 9h sáng mà app báo 2h |
| 99 | 25/11 09:12 | t cũng lỗi |
| 100 | 25/11 09:20 | t muốn phần lập lịch ko chỉ quét csv mà còn quét cả ảnh để tự động convert lịch sang app. tool đc dùng là api trược tiếp của acc gemini. cùng với đó thêm cách lấy gemini api key vào phần hỏi đáp tài liệu nếu trong đó chưa có key |
| 101 | 25/11 09:39 | có mỗi chỗ điền mà chưa có chỗ lưu api key |
| 102 | 25/11 09:43 | cập nhật xong load mãi ko vào đc này |
| 103 | 25/11 09:47 | Đã reboot, vẫn lỗi |
| 104 | 25/11 09:52 | tự động reboot đi |
| 105 | 25/11 10:06 | vẫn quay : <br><br>[dán]: Your app is in the oven<br><br>[     UTC     ] Logs for dp-daily-planner.streamlit.app … *(log triển khai Streamlit Cloud dài 311 nghìn ký tự, xem file xuất gốc)* |
| 106 | 25/11 10:22 | Tạo lại app |
| 107 | 25/11 10:25 | tạo mới cx ko chay jđc |
| 108 | 25/11 23:45 | mạng bình thường nhưng bị vầy |
| 109 | 25/11 23:50 | Vẫn lỗi |
| 110 | 25/11 23:51 | link này https://dp-daily-planner.streamlit.app/~/+/scheduler |
| 111 | 25/11 23:55 | đã chạy đc |
| 112 | 25/11 23:57 | t cop key này làm gì phải alaz đâu nhỉ |
| 113 | 25/11 23:59 | đùa à |
| 114 | 26/11 08:21 | cải thiện cái đoạn vẽ giao giện bằng các con chuột. Mọi interact đều phải là con chuột bê cục ui từ bên ngoài vào, và nễu đổi tác vụ gấp thì các cụ ui rơi từ vị trí con trỏ chuột xuống với tốc độ nhanh, đảm bảo bất kể t có tương tác nnao cũng có thể có hiệu ứng đưa trỏ chuột từ ngoài vào |
| 115 | 26/11 08:36 | hiệu ứng kéo chuột đã đẹp, hitbox ok, nhưng cái khung viền đay xuất hiện trước cả khi kéo hitbox vào, với các khung viền nnay,tạo hiệu ứng cusor vẽ nó ra |
| 116 | 26/11 08:42 | Đúng ý rồi |
| 117 | 26/11 08:46 | theo chia việc thì đưuá nào làm tính năng quét tệp của gmail nhỉ |
| 118 | 26/11 08:48 | thế thì hoàn thiện đi, bắt tệp xong list tệp ra để t duyệt xem nó có đc đưa vào để xếp lịch ko, hay nó là lịch kiểm tra, ... |
| 119 | 27/11 07:28 | nuts manage app ở đâu v, chỉ vị trí |
| 120 | 28/11 22:40 | xem có ccưua nào động vào kể từ lần cuối t thay đổi ko |
| 121 | 28/11 22:51 | luồng như hiện tại đang chưa hợp lý, đáng nhẽ phần gmail theo plan phải đc sort tài liệu ra rồi người dùng tùy chỉ phần trích xuất bài tập và hỏi đáp tài liệu, do luồng hay do thuật toán |
| 122 | 28/11 22:53 | tạo 1 hình ảnh mô tả thứ sẽ trở thành nếu sửa như thế |
| 123 | 28/11 22:56 | ok, bây giừo trong giao diện, các tài liệu chưa duyệnt sẽ nằm trong gmail, người dùng có thể kéo thả ném tài liệu qua các foldẻ khác hoặc tick để chuyển như 1 sự tương tác. 1 cursor ỏe tab khác khi bắt đc tínhiệu sẽ nhận folder và đưa nó di chuyển đến đúng vị trí bài tập hoặc tríích xuất |
| 124 | 28/11 23:10 | trong phần tài liệu này, đưa các file đã đc duyệt lên vị trí màu đỏ, còn các ảnh của file lên vị trí màu tím . tham khảo của google drive |
| 125 | 28/11 23:22 | đã reboot, mẫu thử chay jđc mà sao gamil khác ko chay jđc |
| 126 | 28/11 23:23 | thôi đừng quan tâm |
| 127 | 28/11 23:28 | cái quả lịch thi ở đâu mà làm ngay quả lịch thi to thế |
| 128 | 28/11 23:29 | lịch thi để chung phần lập lịch thôi |
| 129 | 28/11 23:36 | chỉnh thêm, cái thanh này quá xấu, cùng với việc t cần sự tương đồng với google drive |
| 130 | 29/11 13:28 | xem xem pr mới của minh xem nó làm cái gì |
| 131 | 29/11 15:38 | nói tóm gọn xem thuật toán đã sửa những gì |
| 132 | 29/11 15:39 | merge vào |
| 133 | 29/11 15:41 | khi t bấm vào hộp thư, có 2 cursor kéo tác vụ xong bị giật, sau đó những con còn lại mới bắt đầu kéo từ đầu |
| 134 | 29/11 16:02 | sau khi t bấm hộp thư, phải gần 30 giây sau mới load đc hết tab, điều này cũng xảy ra với các phần khác |
| 135 | 29/11 16:10 | tại sao thông báo của trường vẫn bị tag nghi ngờ? do thuật toán à |
| 136 | 29/11 16:20 | là nó gán mặc định tên miền, ngoài là nghi ngờ hết à |
| 137 | 29/11 16:24 | cái thanh trang trong hỏi đáp tài liệu sẽ luôn ở trong tầm nhìncủa người dùng kể cả khi lăn chuột để dễ chịn trnag hơn |
| 138 | 29/11 17:04 | t vẫn chưa biết cái trích xuất bài tập có công dụng gì |
| 139 | 29/11 21:13 | tóm tắt những phần t đã sửa thành file để gửi nho  nam |
| 140 | 29/11 22:00 | 1 khi đã sử dụng cursor để load xong thì các tương tác tiếp theo cursor ko đc đụng vào nữa, ví dụ t kéo thanh số ngày thì sẽ ko đc liên tục hiện ra con trỏ chuột nữa |
| 141 | 29/11 22:02 | phần chờ duyệt - chặn thì ô lý do phải có khi bấm vào |
| 142 | 30/11 14:48 | cái lập lịch đang loạn xì ngậu hết cả lên, nó k đúng ý tưởng của t, cái t cần là người dùng có thể tự chỉnh sửa cả ô lịch nếu muốn, ko cần thiết cái số ngày, bắt đầu từ hay khung giờ học |
| 143 | 30/11 19:10 | bỏ hết mấy cái mẫu đi, giừo có data thật r thì k cần nưa |
| 144 | 01/12 04:47 | Khối xám giờ lên lớp |
| 145 | 01/12 22:01 | @"C:\Users\Neo 16\Downloads\AI_Midterm_Project (6).pdf"<br>ok, dự án có vẻ chốt đc rồi, check lại lần nữa xem đã đúng yêu cầu 1.3 đề tài tự do chưa |
| 146 | 01/12 22:03 | đề cuong đã đc duêtj, dự ấn ko trùng, soạn các phần thiếu còn lại xem |
