# phân tích và thiết kế hàng đợi thanh toán momo

## 1 input / output

| chức năng | dữ liệu nhập (kiểu) | kết quả in ra khi hợp lệ | thông báo trong các bẫy |
|---|---|---|---|
| 1 xem hàng đợi | chọn `1` (chuỗi) | in từng dòng `mã \| sđt \| tiền` và dòng `đang chờ: x yêu cầu` | khi hàng trống vẫn in `đang chờ: 0 yêu cầu` |
| 2 gửi yêu cầu | chọn `2` số điện thoại (chuỗi) số tiền (chuỗi số nguyên) | `đã nhận ycxxxxx: số_tiềnđ` | sđt sai báo `lỗi: số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0` tiền sai báo `lỗi: số tiền phải là số nguyên từ 1000 đến 50000000` |
| 3 xử lý yêu cầu | chọn `3` số `k` (chuỗi số nguyên dương) | in từng dòng `đã xử lý ycxxxxx: số_tiềnđ` đúng thứ tự gửi trước xử lý trước | `k` lớn hơn số đang chờ thì xử lý hết `k` sai báo `lỗi: số yêu cầu phải là số nguyên dương` hàng trống báo `lỗi: không có yêu cầu đang chờ` |
| 4 đo ba cách cài hàng đợi | chọn `4` (chuỗi) | bảng thời gian ms với `n` bằng `20000` `40000` `80000` và dòng số byte của `list` với `deque` ở `80000` phần tử | dựng 3 hàng đợi ngoài phần tính giờ để đo đúng thao tác lấy hết và dùng `sys getsizeof` trên máy đang chạy |
| 5 thoát | chọn `5` hoặc nhập sai menu | chọn `5` in `momo cảm ơn bạn!` rồi dừng | nhập ngoài 1 đến 5 in `lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5` rồi quay lại menu |

## 2 luồng chương trình

khởi tạo hàng đợi mẫu gồm 4 yêu cầu bằng `make_queue` rồi vào vòng lặp vô hạn in menu chính và đọc lựa chọn từ bàn phím
nếu chọn `1` thì duyệt qua hàng đợi in thông tin từng yêu cầu và tổng số đang chờ
nếu chọn `2` thì nhập số điện thoại và số tiền rồi gọi `submit` nếu hợp lệ thì thêm vào cuối hàng đợi và báo đã nhận còn sai thì bắt `valueerror` để in lỗi và không dừng chương trình
nếu chọn `3` thì nhập `k` rồi gọi `process` dùng `popleft` lấy tối đa `k` yêu cầu đầu hàng và in ra nếu `k` sai hoặc hàng trống thì bắt `valueerror` để in lỗi
nếu chọn `4` thì gọi `bench_drain` đo 3 mức `20000` `40000` `80000` và gọi `memory_report` đo `80000` phần tử rồi in bảng kết quả
nếu chọn `5` thì in lời cảm ơn và thoát vòng lặp còn nhập khác 1 đến 5 thì báo lựa chọn không hợp lệ và lặp lại

## 3 thời gian

| cách | lấy một phần tử (big-o) | lấy hết n phần tử (big-o) |
|---|---|---|
| list pop(0) | o(n) | o(n^2) |
| linkedqueue | o(1) | o(n) |
| deque popleft | o(1) | o(n) |

phiên bản python 3 14 0 trên windows

| n | list pop(0) (ms) | linkedqueue (ms) | deque (ms) |
|---|---|---|---|
| 20000 | 656 | 6 | 1 |
| 40000 | 2346 | 6 | 2 |
| 80000 | 10182 | 12 | 3 |

khi `n` tăng gấp đôi từ `20000` lên `40000` rồi `80000` thì `list pop(0)` tăng khoảng 4 lần mỗi bước vì độ phức tạp là `o(n^2)` do mỗi lần xóa đầu phải dời toàn bộ phần tử còn lại sang trái
trong khi đó `linkedqueue` và `deque` chỉ tăng khoảng 2 lần khi `n` gấp đôi vì mỗi thao tác lấy ở đầu đều là `o(1)` nên lấy hết `n` phần tử chỉ tốn `o(n)`

## 4 bộ nhớ

ở mức `80000` phần tử đo trên máy thì `list` chiếm `640056 byte` còn `deque` chiếm `660760 byte` tức `deque` tốn hơn `20704 byte` khoảng 3% vì `deque` quản lý dữ liệu theo các khối mảng liên kết hai đầu
so với `deque` thì `linkedqueue` tự cài chậm hơn vài lần dù cùng `o(n)` vì viết bằng python thuần còn `deque` viết bằng ngôn ngữ c tối ưu sẵn
về bộ nhớ thì `linkedqueue` tốn hơn nhiều do mỗi phần tử phải cấp phát thêm một đối tượng `node` riêng chứa con trỏ `next` còn `deque` gom nhiều phần tử vào cùng một khối nên tiết kiệm hơn
về công sức bảo trì thì `deque` có sẵn trong thư viện chuẩn đã được kiểm thử kỹ nên không mất công tự viết và sửa lỗi như `linkedqueue`

## 5 kết luận

hệ thống hàng đợi thanh toán của momo nên chọn `collections deque` vì thao tác thêm cuối và lấy đầu đều đạt `o(1)` chạy rất nhanh kể cả lúc cao điểm có hàng chục nghìn yêu cầu bộ nhớ gọn hơn `linkedqueue` và không tốn công tự bảo trì
