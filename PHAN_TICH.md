# Phân tích và thiết kế: màn hình bếp Jollibee

## 1. Input / Output

Hàm nghiệp vụ trong `man_hinh_bep.py` không `input()`, không `print()`; dữ liệu sai thì ném `ValueError(<thông báo>)`, `main.py` bắt và in `Lỗi: <thông báo>`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem màn hình | Không có (gõ `1`) | Mỗi đơn một dòng `JBxxx \| món` (cũ nhất trước), rồi `Đang hiện <k>/6 đơn` | Chưa đủ N (Bẫy 3): hiện tất cả các đơn đang có đúng thứ tự, ví dụ `Đang hiện 5/6 đơn` |
| 2. Thêm đơn | Tên món (chuỗi) | `Đã thêm JB006: Cơm gà sốt cay.`; nếu màn hình đã đủ 6 đơn thì in thêm `<mã đơn cũ nhất> rời màn hình.` | Bẫy 1: chỉ khi đủ 6 đơn mới in `JB001 rời màn hình.` và đó đúng là đơn cũ nhất. Bẫy 2: sau khi bếp bỏ một đơn thì màn hình còn chỗ, thêm đơn không đẩy đơn nào ra, không in dòng `rời màn hình`. Bẫy 4: tên món trống, chỉ có khoảng trắng hoặc dài hơn 40 ký tự: `Lỗi: Tên món phải có từ 1 đến 40 ký tự`; không cấp mã, không thêm đơn |
| 3. Bếp làm xong đơn | Mã đơn (chuỗi, gõ thường hay thừa khoảng trắng đều được) | `Đã xong JB004: Gà giòn 1 miếng.` | Bẫy 4: mã không có trên màn hình (kể cả đơn đã rời màn hình hoặc đã làm xong rồi): `Lỗi: Đơn JB001 không có trên màn hình` |
| 4. Đo ba cách | Không có (gõ `4`) | Bảng `n \| del items[0] (ms) \| cắt lát (ms) \| deque (ms)` với n = 1000, 2000, 4000 | Không có lỗi |
| 5. Thoát | Không có (gõ `5`) | `Bếp đóng ca. Tạm biệt!` rồi kết thúc | Không có |
| Menu sai | Bất kỳ chuỗi nào khác 1-5 (kể cả rỗng) | Không có | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi in lại menu |

## 2. Luồng chương trình

```text
board = make_board()        # deque(maxlen=6) có 5 đơn
lặp mãi:
    in menu; đọc lựa chọn (bỏ khoảng trắng hai đầu)
    "1": in từng đơn trong board.orders rồi "Đang hiện k/6 đơn"
    "2": đọc món -> add_order:
            bỏ khoảng trắng; độ dài ngoài 1..40 -> ValueError (không cấp mã)
            issued += 1; đơn mới = ("JB" + issued 3 chữ số, món)
            nếu len(orders) == maxlen: đơn bị đẩy ra = orders ở đầu (cũ nhất) ; ngược lại None
            orders.append(đơn mới)      # maxlen tự bỏ đơn cũ nhất
         in "Đã thêm ...", nếu có đơn bị đẩy ra thì in "<mã> rời màn hình."
    "3": đọc mã -> finish: mã viết hoa, bỏ khoảng trắng; tìm đơn có mã đó trong orders
            thấy: orders.remove(đơn), trả về đơn ; không thấy: ValueError("Đơn <mã> không có trên màn hình")
         in "Đã xong <mã>: <món>."
    "4": bench_window((1000, 2000, 4000), m=20000) -> in bảng
    "5": in lời tạm biệt; thoát vòng lặp
    khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    ValueError -> in "Lỗi: ..." ; hết dữ liệu nhập/Ctrl+C -> thoát êm ; lỗi bất ngờ -> in "Lỗi: ..." và đi tiếp
```

Bẫy 1 và 2 cùng được xử lý bằng một điều kiện: đơn bị đẩy ra chỉ khi `len(orders) == maxlen` (đủ 6). Vì đơn mới được thêm vào bên phải, phần tử bên trái là cũ nhất, và `maxlen` bỏ đúng phần tử đó. Mã đơn lấy từ bộ đếm `issued` chỉ tăng nên đơn đã bỏ không bao giờ bị cấp lại mã.

## 3. Ba cách giữ N phần tử gần nhất

| Cách | Mỗi lần thêm (Big-O theo N) | m lần thêm |
|---|---|---|
| `del items[0]` | O(N): xóa phần tử đầu phải dời N-1 phần tử còn lại sang trái | O(m·N) |
| cắt lát `items[-n:]` | O(N): mỗi lần tạo list mới chép N phần tử (và list cũ bị hủy) | O(m·N), hệ số lớn hơn `del` vì còn cấp phát và chép |
| `deque(maxlen=N)` | O(1): `append` ở một đầu, `maxlen` tự bỏ phần tử ở đầu kia | O(m), không phụ thuộc N |

Phiên bản Python, máy đo: Python 3.12.3, Linux, CPU Intel Xeon 2.30 GHz (1 nhân). m = 20.000, mỗi ô lấy lần chạy nhanh nhất trong 3 lần. Tôi chạy chức năng 4 ba lần; số hơi dao động giữa các lần (máy dùng chung) nhưng xu hướng giống nhau. Bảng là lần chạy đầu.

| N | del items[0] (ms) | cắt lát (ms) | deque (ms) |
|---|---|---|---|
| 1.000 | 1.8 | 27.9 | 0.4 |
| 2.000 | 2.8 | 57.9 | 0.4 |
| 4.000 | 3.8 | 112.6 | 0.4 |

Khi N gấp đôi:

- `del items[0]`: tăng khoảng 1,6 lần rồi 1,4 lần, thấp hơn lý thuyết 2 lần. Lý do: việc dời phần tử của list là một lệnh sao chép bộ nhớ liên tục rất nhanh, nên với N nhỏ thời gian của vòng lặp Python (cố định theo m) chiếm phần lớn; N còn lớn hơn nữa thì mới tiến gần tới 2 lần.
- cắt lát: tăng khoảng 2,1 lần và 1,9 lần, tức khoảng 2 lần, khớp O(m·N).
- deque: gần như không đổi (khoảng 1 lần), khớp O(m).

Với N = 4.000, deque nhanh hơn `del items[0]` khoảng 9 lần và nhanh hơn cắt lát khoảng 280 lần. Con số tuyệt đối khác với máy soạn đề (Python 3.10) nhưng thứ tự và xu hướng giống nhau.

## 4. finish và kết luận

`finish` dùng `deque.remove`, tìm theo giá trị từ đầu rồi gỡ phần tử ở giữa, tốn O(N). Với màn hình chỉ có **6 đơn** thì tối đa 6 phép so sánh, đo được cỡ vài micro giây (khoảng 3 đến 7 µs trên máy tôi), nên chấp nhận được, và bếp chỉ bấm vài lần mỗi phút. Dùng `remove` còn có lợi là giữ nguyên thứ tự các đơn còn lại và `maxlen` vẫn hoạt động.

Nếu N là **100.000**: mỗi lần `finish` phải quét và dồn tối đa 100.000 phần tử. Đo thử trên máy tôi, `remove` một đơn ở cuối mất khoảng 1,6 ms, còn cách duyệt tìm bằng vòng lặp Python rồi `remove` (như `finish`) mất khoảng 12 ms. Mỗi lần còn chấp nhận được, nhưng nếu hệ thống báo cáo bỏ sự kiện liên tục (hàng nghìn lần mỗi giây) thì O(N) mỗi lần sẽ nghẽn. Khi đó nên thêm chỉ mục phụ (ví dụ `dict` từ mã sang đơn, đánh dấu "đã làm xong" thay vì gỡ khỏi giữa deque rồi bỏ qua khi hiển thị), hoặc dùng cấu trúc khác như `OrderedDict`.

Kết luận cho Jollibee:

- Màn hình bếp N = 6: dùng `deque(maxlen=6)` là đủ và đơn giản nhất; việc đơn cũ nhất tự rời màn hình do `maxlen` đảm nhiệm, không cần viết mã xóa.
- Hệ thống báo cáo giữ N hàng nghìn sự kiện gần nhất: chuyển sang `deque(maxlen=N)`. Mỗi lần thêm O(1) và không đổi khi N tăng, trong khi cắt lát chậm tăng gần tuyến tính theo N (N = 4.000 chậm hơn deque khoảng 280 lần) và `del items[0]` cũng tăng theo N (chậm hơn khoảng 9 lần).
