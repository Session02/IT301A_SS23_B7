# Phân tích lỗi: `measure` (KiotViet, bảng số đo sai)

> Đề không kèm file test, nên 7 test trong `test_do_hieu_nang.py` là mình tự viết.

Mã cũ có **ba lỗi** trong `measure`: (a) `data = make_input(n)` nằm **trong** phần bấm giờ và trong vòng `repeat`; (b) giữ lần **lớn nhất** (`best = 0` và `elapsed > best`); (c) không đổi giây sang mili giây.

## 1. Thời gian "thật" với n = 1.000 và việc mã cũ bấm giờ

- `load_catalog(1000)`: `0.05 × 1000 / 1000` = **0,05 giây = 50 ms**.
- `scan_catalog` không bị máy làm chậm: `0.002 × 1000 / 1000` = **0,002 giây = 2 ms**.
- Mã cũ đọc đồng hồ `start` **trước** `make_input(n)` và `elapsed` **sau** `func(data)`, nên bấm giờ **cả hai việc**: tạo dữ liệu (50 ms) cộng quét (2 ms) cộng phần máy chậm: 52 ms + nhiễu.

## 2. Dòng đặt việc tạo dữ liệu vào phần bấm giờ

Dòng `data = make_input(n)` nằm **sau** `start = clock()` và **trong** vòng `for _ in range(repeat)`. Trái **bước B1** (gọi `make_input(n)` **một lần, ngoài phần bấm giờ**). Hệ quả thứ hai: `make_input` bị gọi `repeat` lần thay vì 1, tức **thừa `repeat - 1` = 4 lần** (5 lần so với 1) cho mỗi kích thước. Đó cũng là lý do thời gian "sắp xếp" gần bằng thời gian sinh dữ liệu mà kỹ sư thấy.

## 3. Mã cũ giữ lần nào, sửa thế nào

Mã cũ giữ lần chạy **lớn nhất**: `best = 0` rồi `if elapsed > best: best = elapsed`. Lần chậm nhất là lần bị máy bận nhiều nhất (nhiễu lớn nhất), không phản ánh chi phí của chính hàm; đặc tả (B3) nói giữ lần **nhỏ nhất**. Sửa: khởi tạo `best = None` (không dùng 0 vì 0 nhỏ hơn mọi thời gian nên điều kiện `<` sẽ không bao giờ đổi) và `if best is None or elapsed < best: best = elapsed`.

## 4. Vì sao ra "0.056"

Đồng hồ trả **giây**; bảng ghi **mili giây**. Mã cũ quên nhân 1000. Lần lớn nhất ở n = 1.000: 0,05 + 0,002 + 0,004 (nhiễu lớn nhất) = **0,056 giây**, in ra "0.056 ms" trong khi thực ra là 56 ms. Mã mới ghi `(n, best * 1000)`.

## 5. Sau khi sửa: tính tay bốn dòng

`NOISE = [0.004, 0.0, 0.001, 0.0005, 0.002]`, `repeat = 5` đúng bằng độ dài `NOISE`, nên mỗi kích thước chạy đủ năm giá trị nhiễu (lần chạy toàn cục 0..4 cho n = 1.000, 5..9 cho n = 2.000, ...). Thời gian đo mỗi lần = quét + nhiễu; nhỏ nhất khi nhiễu = 0.0, tức **lần chạy thứ hai** (chỉ số 1 trong `NOISE`) của mỗi kích thước.

| n | `scan_catalog` thuần | Nhiễu của lần giữ | Giữ (giây) | Mili giây | Tỉ lệ |
|---|---|---|---|---|---|
| 1.000 | 0,002 | 0,0 | 0,002 | **2.000** | |
| 2.000 | 0,004 | 0,0 | 0,004 | **4.000** | x2.0 |
| 4.000 | 0,008 | 0,0 | 0,008 | **8.000** | x2.0 |
| 8.000 | 0,016 | 0,0 | 0,016 | **16.000** | x2.0 |

(Mã cũ giữ lần lớn nhất: nhiễu 0,004 và cộng thêm thời gian tạo dữ liệu, ra 0,056 / 0,108 / 0,212 / 0,420.) Lưu ý: nhiễu 0 ở lần thứ hai nên tỉ lệ 2.0 đúng; nếu nhiễu giữ lại khác nhau giữa các kích thước thì tỉ lệ sẽ lệch (như 1.9 ở bảng cũ).

## 6. Vì sao nhận tham số `clock`

Test **không phụ thuộc máy chấm**: truyền đồng hồ giả lập (`SimClock`) thì thời gian là con số tính trước, kết quả tái lập chính xác (2, 4, 8, 16 ms). Nếu gọi thẳng `time.perf_counter`, số đo thay đổi theo máy bận, test dễ lúc xanh lúc đỏ và không so được với con số đúng. Ngoài ra còn cho phép thử các tình huống khó tạo bằng đồng hồ thật như "lần chậm nhất nằm đầu", "make_input mất 10 giây". Không truyền `clock` thì dùng `time.perf_counter` như đặc tả.

## 7. Năm bộ thử (đã chạy thật, đồng hồ giả lập)

| # | Tình huống | Mong đợi | Kết quả thật (mã mới) | Mã cũ |
|---|---|---|---|---|
| 1 | `repeat = 1`, hàm tốn 0,003 giây | `[(7, 3.0)]` | `[(7, 3.0)]` | `[(7, 0.003)]` (thiếu nhân 1000) |
| 2 | `sizes` rỗng | `[]` | `[]` | `[]` |
| 3 | lần chậm nhất nằm đầu: 0,009; 0,003; 0,004 | 3.0 ms | `[(5, 3.0)]` (3.000000000000001 do số thực) | `[(5, 0.009)]` |
| 4 | lần chậm nhất nằm cuối: 0,003; 0,004; 0,009 | 3.0 ms | `[(5, 3.0)]` | `[(5, 0.009)]` |
| 5 | `make_input` mất 10 giây, hàm 0,003 giây | 3.0 ms | `[(100, 3.0000000000001137)]` ≈ 3.0 | `[(100, 10.003)]` |

(Các số lẻ ở cuối là sai số số thực, `table` làm tròn 3 chữ số nên in `3.000`. Test dùng `pytest.approx`.)

Mình thêm kiểm tra `repeat < 1` báo `ValueError("repeat phải từ 1 trở lên")` để khỏi gặp lỗi khó hiểu khi `best` còn `None`; đề không nêu trường hợp này.

## 8. Kiểm tra

`python do_hieu_nang.py` in đúng 4 dòng của đề; `pytest -q`: 7 test xanh (mình tự viết).
