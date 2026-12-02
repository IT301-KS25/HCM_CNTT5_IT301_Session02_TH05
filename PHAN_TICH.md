# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lượt gần nhất | k (chuỗi, đổi sang int) | k dòng <i>. <HH:MM> \| <mã thẻ>, mới nhất trước; k lớn hơn số lượt thì in tất cả | k không phải số nguyên dương: Lỗi: Số lượt phải là số nguyên dương |
| 2. Ghi lượt mới | mã thẻ (str), giờ HH:MM (str) | Đã ghi lượt <mã> lúc <HH:MM>. Tổng <n> lượt. | Mã sai: Lỗi: Mã thẻ phải gồm VT và 4 chữ số; giờ sai dạng: Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59; giờ lùi: Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>) (bằng giờ lượt cuối vẫn hợp lệ) |
| 3.1 Đếm theo thẻ | mã thẻ (str, không phân biệt hoa thường) | Thẻ <MÃ> quẹt <số> lượt. | Không có thẻ thì ra 0 lượt |
| 3.2 Giờ đông nhất | không | Giờ đông nhất: HH:00-HH:59 với <số> lượt. (bằng nhau lấy giờ sớm hơn) | Nhật ký rỗng: Nhật ký đang trống. |
| 4. Đo hiệu năng | không (n = 20.000, 40.000, 80.000) | Bảng thời gian (ms) và tỉ lệ so với n trước | Không có |
| Menu chính | lựa chọn (str) | Chạy chức năng tương ứng; 5 thì Đã lưu nhật ký. Tạm biệt! | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |
| Menu phụ | lựa chọn (str) | Chạy tra cứu tương ứng | Lựa chọn không hợp lệ. |

## 2. Luồng chương trình


logs = make_logs()
lặp mãi:
    in menu chính, đọc lựa chọn
    nếu 1: hỏi k -> sai thì báo lỗi; đúng thì in latest(logs, k)
    nếu 2: hỏi mã thẻ, giờ -> add_swipe; ValueError thì in "Lỗi: ..."; đúng thì in tổng lượt
    nếu 3: hỏi 1 hoặc 2 -> count_card hoặc busiest_hour; khác thì báo không hợp lệ
    nếu 4: benchmark(SIZES) -> in bảng, tính tỉ lệ so với dòng trước
    nếu 5: in lời chào, thoát vòng lặp
    khác: báo lựa chọn không hợp lệ, hỏi lại


Các hàm trong quet_the.py không gọi input()/print(); chỉ main.py làm việc với bàn phím và màn hình. Lỗi nghiệp vụ được báo bằng ValueError, main.py bắt lại và in ra nên chương trình không bị dừng.

## 3. Big-O

(n = số lượt trong nhật ký, k = số lượt cần xem)

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt gần nhất | O(k) | O(k) | Cắt k phần tử cuối rồi đảo, không duyệt cả n; tạo list kết quả k phần tử |
| Ghi lượt | O(1) | O(1) | Chỉ so với lượt cuối (nhật ký đã xếp theo giờ) rồi append |
| Đếm theo thẻ | O(n) | O(1) | Duyệt hết n lượt một lần, chỉ dùng một biến đếm |
| Giờ đông nhất | O(n) | O(1) | Duyệt n lượt một lần; list 24 bộ đếm cố định, không tăng theo n (tìm max và index trên 24 phần tử là O(1)) |

## 4. Số đo trên máy của bạn


| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 1.26 | 2.05 |
| 40.000 | 2.36 (x1.9) |  3.55 (x1.7)|
| 80.000 | 3.40 (x1.4) |  6.75 (x1.9)|

Nhận xét:
- Cả hai thao tác đều O(n) nên khi n gấp đôi, thời gian dự kiến tăng khoảng 2 lần. Bảng của tôi cho tỉ lệ khoảng ... (điền theo số đo), (khớp / lệch ít) so với Big-O.
- Không kết luận từ một lần chạy vì một lần đo bị nhiễu: máy đang chạy tiến trình khác, bộ nhớ đệm (cache) CPU, lần chạy đầu thường chậm hơn. Vì vậy timeit lặp nhiều lần rồi chia trung bình, và nên chạy bảng vài lần để thấy tỉ lệ ổn định quanh 2.
- Với 200.000 lượt, hai thao tác này mất khoảng vài chục ms, nằm xa giới hạn 3 giây. Thời gian tăng tuyến tính theo n nên gấp đôi nhật ký chỉ làm tra cứu chậm gấp đôi, chưa cần nâng cấp máy chủ.