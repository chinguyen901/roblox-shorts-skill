# Luật kiếm tiền YouTube Shorts cho video làm bằng AI (BẮT BUỘC cho mọi video)

Đối chiếu với trang trợ giúp chính thức ngày **2026-12-29** (link ở cuối). Chính sách đổi thì đọc lại trang gốc rồi sửa file này. Không luật nào bảo đảm được duyệt; mục tiêu là giảm rủi ro.

## A. Nội dung của mỗi video

1. **Nguyên bản.** Truyện, nhân vật, cảnh, âm thanh tự làm. Không chép nhân vật, cốt truyện, thiết kế của kênh hay tác phẩm khác. YouTube nêu ví dụ được phép: dùng AI để dựng hình cho nhân vật và truyện do mình nghĩ ra.
2. **Không hàng loạt, không khuôn mẫu** ("inauthentic content"). Cấm cùng tình huống với cùng kết cục, đổi vài chi tiết. So với 5 video gần nhất phải khác ít nhất 3 trong 6 yếu tố: xung đột, địa điểm, nhân vật phụ, thể loại/giọng, cấu trúc kể, cách kết.
3. **Mạch truyện rõ:** mở đầu, leo thang, cao trào, kết; cảnh nối nhau theo nhân quả. Cấm ghép cảnh rời để gây sốc hay tò mò.
4. **Dấu ấn riêng:** ít nhất một ý, chi tiết hoặc cú lật là của tác giả.
5. **An toàn cho quảng cáo:** không máu me, không chấn thương nhìn thấy hậu quả, không tán dương bạo lực, không nội dung mà mục đích chỉ để gây sốc, không chủ đề người lớn đặt trong hình thức trẻ con, không nhân vật làm trẻ sợ. Áp dụng cả cho tiêu đề, mô tả, thumbnail, hashtag.
6. **Không lừa người xem:** không tin giả, người thật, giọng người thật; không nhân vật đóng vai chuyên gia cho lời khuyên y tế, pháp lý, tài chính; không nói truyện là thật.
7. **Không bắt chước được hành vi nguy hiểm.**

## B. Kỹ thuật đăng

1. Dọc hoặc vuông, **tối đa 3 phút** thì mới là Short.
2. **Short dài hơn 1 phút mà có claim Content ID bất kỳ sẽ bị chặn toàn cầu** và không kiếm được tiền. Vì vậy chỉ dùng nhạc và âm thanh tự tổng hợp (town) hoặc do mình làm. Không nhạc tải về, không nhạc trong video mẫu.
3. Không tự nhận là nội dung chính thức của Roblox.

## C. Khai báo khi upload

- **AI:** YouTube không bắt khai báo với hoạt hình rõ ràng không thật. Dự án vẫn ghi `ai_disclosure` trong `publish.json` để anh quyết định. Nếu có cảnh trông như thật thì bắt buộc bật.
- **Made for kids:** phải trả lời cho từng video, khai đúng (COPPA). Nhân vật hoạt hình là một yếu tố YouTube xét tới, nên viết truyện cho người xem chung (teen và người lớn vẫn hiểu, không nhắm riêng trẻ em) và khai đúng như nội dung. Video "made for kids" bị hạn chế quảng cáo và tính năng; không khai sai để né.

## D. Điều kiện kênh (YPP)

1.000 người đăng ký và một trong hai: 10 triệu lượt xem Shorts hợp lệ trong 90 ngày, hoặc 4.000 giờ xem trong 12 tháng (giờ xem từ feed Shorts không tính). Không có gậy Community Guidelines. Có cập nhật điều khoản YPP từ 2027-02-01: kênh đã trong YPP cần chấp nhận trong YouTube Studio trước **2027-01-31**. Chính sách xét cả kênh, không chỉ từng video.

## E. Policy gate

Dashboard chạy công đoạn **Kiểm chính sách** sau khi anh duyệt kịch bản, trước giọng đọc. Máy so trùng lời với các video đã duyệt; model chấm các mục dưới đây. Có mục FAIL thì quay về bước duyệt kịch bản, không sản xuất.

| id | PASS khi |
|---|---|
| `original` | Truyện và nhân vật tự nghĩ, không chép |
| `varied` | Khác ≥3/6 yếu tố so với từng video trong 5 video gần nhất |
| `narrative` | Có nhân quả từ mở đầu đến kết |
| `creative` | Có dấu ấn riêng |
| `ad_safe` | Đạt mục A5 |
| `honest` | Đạt mục A6, A7 |
| `audience` | Viết cho người xem chung, xác định rõ có made for kids hay không |

Làm phim bằng chat cũng phải chấm đủ bảng này, ghi `policy_gate.md` (mỗi mục một dòng `PASS - …` / `FAIL - …`) vào thư mục phim, và thêm dòng vào `<workspace>/channel/episodes.json` khi video được duyệt.

## Nguồn

- [Channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- [Shorts monetization policies](https://support.google.com/youtube/answer/12504220?hl=en)
- [YouTube Partner Program](https://support.google.com/youtube/answer/72851?hl=en)
- [Disclosing altered or synthetic content](https://support.google.com/youtube/answer/14328491?hl=en)
- [Advertiser-friendly guidelines](https://support.google.com/youtube/answer/6162278?hl=en)
- [Made for kids](https://support.google.com/youtube/answer/9528076?hl=en)
- [Three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en)
