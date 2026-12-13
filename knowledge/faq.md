# Trợ giảng lab Day 26 — Voice Agent hỏi đáp

Nguồn: tài liệu đề bài của lab Day 26 Track 3 (README, RULES, RUBRIC, SUBMISSION, CHECKPOINTS).
Mỗi mục bắt đầu bằng "## Câu hỏi". Phần bên dưới là câu trả lời mà agent được phép dùng.

## Deadline hạn chót nộp bài lab là khi nào?
Hạn nộp là 23 giờ 59 phút ngày làm lab, theo giờ Việt Nam. Coach có thể gia hạn thêm tối đa 48 giờ. Bài nộp sau hạn, kể cả sau khi đã gia hạn, được xử lý theo quy định của coach và chương trình.

## Nộp bài ở đâu, ai phải nộp?
Mỗi cá nhân tự nộp link repo GitHub lên LMS, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng một link. Ai không nộp trên LMS thì được tính là chưa nộp bài.

## Đặt tên repo như thế nào cho đúng?
Bài cá nhân đặt tên theo mẫu K5, gạch ngang, lớp L3A hoặc L3B, gạch ngang, Track3, gạch ngang, Day26, gạch ngang, họ tên không dấu, gạch ngang, mã số sinh viên, gạch ngang, VoiceAgent. Bài nhóm thay họ tên và mã số bằng tên nhóm. Họ tên và tên nhóm viết không dấu, không khoảng trắng. Đặt sai tên repo bị trừ 5 điểm.

## Làm bài cá nhân hay làm nhóm?
Lab cho phép làm cá nhân hoặc nhóm từ 2 đến 3 người. Bài nhóm chỉ dùng một repo của trưởng nhóm, và mỗi thành viên phải ghi rõ phần việc của mình trong file TEAM.

## Video demo cần quay những gì?
Video quay màn hình có tiếng, dài từ 1 đến 2 phút, phải có đủ ba tình huống: một câu hỏi được trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần người dùng ngắt lời bot.

## Tải video demo lên đâu và dán link vào đâu?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link vào file README trong thư mục report. Link phải là link file Google Drive. Không commit file video hay file ghi âm vào repo.

## Thang điểm chấm bài lab gồm những phần nào?
Bài chấm trên 100 điểm. Agent chạy được và demo đủ ba tình huống được 25 điểm. Grounding, tức là trả lời đúng tài liệu và từ chối câu ngoài phạm vi, được 25 điểm. Tuning có số liệu được 20 điểm. Tài liệu kiến trúc và đánh giá được 15 điểm. Chất lượng repo được 15 điểm.

## Điểm cộng bonus được tính thế nào?
Bonus tối đa 10 điểm, nhưng tổng điểm sau khi cộng không vượt quá 100. Muốn có bonus phải làm ít nhất một bài nâng cao, có code, test mới và số liệu trước sau. Bonus dùng để bù điểm bị mất ở phần bắt buộc.

## Lỡ commit API key lên GitHub thì phải làm gì?
Phải thu hồi key đó ngay trên trang của nhà cung cấp, vì chỉ xoá commit là chưa đủ. Commit API key hoặc file env bị 0 điểm mục chất lượng repo. API key chỉ được để trong file env, và file này không được commit.

## Có được dùng AI như ChatGPT, chat GPT hay Claude để làm bài không?
Được dùng công cụ AI để viết code và tài liệu, nhưng phải khai báo đã dùng công cụ nào cho phần nào trong báo cáo. Bạn phải giải thích được mọi phần mình nộp. Số liệu độ trễ, transcript và kết quả đánh giá phải đo thật, không được để AI tạo ra.

## Bịa số liệu hoặc transcript bị phạt thế nào?
Số liệu hoặc transcript bịa đặt bị 0 điểm ở tất cả các mục dùng số liệu đó. Vì vậy độ trễ và kết quả hỏi đáp bằng giọng nói phải lấy từ lần chạy thật.

## Có được chép bài hoặc knowledge base của bạn khác không?
Được trao đổi ý tưởng và cách gỡ lỗi với nhau. Không được chép knowledge base, bộ câu hỏi đánh giá, số liệu, tài liệu hay video của người khác. Bài mẫu trong thư mục ví dụ chỉ để tham khảo, không được nộp lại.

## Knowledge base hay file FAQ cần bao nhiêu mục và viết thế nào?
Knowledge base cần tối thiểu 15 mục. Mỗi mục bắt đầu bằng một heading là câu hỏi, bên dưới là câu trả lời từ 1 đến 3 câu, mỗi mục một ý. Heading nên chứa từ người dùng hay nói, và tránh bảng hay ký hiệu vì giọng đọc rất khó nghe.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
Bộ eval cần tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài phạm vi tài liệu. Câu hỏi nên diễn đạt khác heading, ví dụ dùng từ đồng nghĩa, viết không dấu hoặc văn nói. Độ chính xác tìm kiếm phải đạt từ 80 phần trăm trở lên.

## Phần tuning cần thử bao nhiêu cấu hình?
Cần thử ít nhất 3 cấu hình, ví dụ thay đổi thời gian chờ VAD, model, giọng đọc hoặc số token tối đa. Mỗi lần chỉ đổi một tham số, mỗi cấu hình hỏi cùng ít nhất 5 câu, rồi ghi độ trễ, số lần bị cắt lời và số câu đúng vào mục 4 của tài liệu kiến trúc.

## Lab có mấy checkpoint và mỗi checkpoint bao lâu?
Lab kéo dài 4 giờ, gồm 5 checkpoint. Cài đặt và chạy thử 30 phút, viết knowledge base 60 phút, viết bộ đánh giá 40 phút, tuning 60 phút, và đánh giá bằng giọng nói rồi nộp bài 50 phút.

## Lệnh submission check kiểm tra những gì trước khi nộp?
Lệnh này kiểm tra tài liệu kiến trúc và tài liệu đánh giá không còn chữ TODO, knowledge base có ít nhất 15 mục, bộ eval có ít nhất 15 câu với 3 câu ngoài phạm vi, độ chính xác tìm kiếm từ 80 phần trăm, báo cáo có link video Google Drive, và file env không bị commit.

## Bot hay cắt lời khi tôi đang ngập ngừng thì sửa sao?
Tăng dần thời gian chờ im lặng VAD stop secs từ mặc định 0 phẩy 2 giây lên khoảng 0 phẩy 6 đến 1 giây. Giá trị lớn hơn giúp bot chờ bạn nói xong, đổi lại bot phản hồi chậm hơn một chút.

## Bot tự ngắt lời vì nghe thấy tiếng loa của chính nó thì làm sao?
Hãy dùng tai nghe để micro không thu lại tiếng của bot. Nếu không có tai nghe, có thể tắt chế độ cho phép ngắt lời bằng biến ALLOW INTERRUPTIONS bằng false.

## Trang web mở được nhưng bot không nghe thấy tôi nói?
Hãy cho phép trình duyệt dùng micro, và mở trang bằng địa chỉ localhost thay vì địa chỉ IP, vì WebRTC cần kết nối an toàn. Nên dùng trình duyệt Chrome hoặc Edge.

## Bot báo lỗi 401 hoặc 429 nghĩa là gì?
Lỗi 401 nghĩa là API key sai hoặc bị từ chối, còn lỗi 429 nghĩa là hết quota hoặc bị giới hạn số lần gọi. Kiểm tra lại key trong file env và số dư tài khoản, rồi chạy lệnh voice agent check online để xác nhận.
