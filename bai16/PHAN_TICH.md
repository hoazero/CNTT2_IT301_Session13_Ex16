# PHÂN TÍCH VÀ THIẾT KẾ: ĐIỂM ĐÁNH GIÁ TÀI XẾ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `averages_v1` | `ratings`: list các tuple `(mã tài xế, số sao)`; `drivers`: list mã tài xế | Dictionary `{mã tài xế: (điểm trung bình, số đánh giá hợp lệ)}` | Chuẩn hóa mã tài xế; bỏ qua số sao không hợp lệ; tài xế không có đánh giá trả về `(None, 0)`; bỏ qua tài xế ngoài danh sách |
| `averages_v2` | Tương tự `averages_v1` | Dictionary có kết quả giống V1, giữ thứ tự `drivers` | Xử lý giống V1 nhưng tổng hợp bằng Dictionary |
| `warning_lines` | `ratings`: list tuple; `drivers`: list mã tài xế; `threshold`: số thực hoặc số nguyên | Danh sách các dòng cảnh báo cho tài xế có ít nhất 3 đánh giá hợp lệ và điểm trung bình nhỏ hơn ngưỡng | Không cảnh báo tài xế chưa có đánh giá, có dưới 3 đánh giá hoặc điểm trung bình lớn hơn hoặc bằng ngưỡng |

**Giải thích Input:**

- `ratings`: Danh sách các đánh giá theo thứ tự thời gian. Mỗi phần tử gồm mã tài xế và số sao.
- `drivers`: Danh sách mã tài xế cần thống kê, có thể chứa mã viết thường hoặc khoảng trắng.
- `threshold`: Ngưỡng điểm dùng để xác định tài xế cần nhắc nhở.

**Giải thích Output:**

- Mã tài xế được chuẩn hóa bằng hàm `normalize()`.
- Điểm trung bình được tính bằng tổng số sao chia cho số đánh giá hợp lệ và làm tròn 2 chữ số bằng `round()`.
- Nếu không có đánh giá hợp lệ, kết quả là `(None, 0)`.
- Chỉ những tài xế có trong `drivers` mới xuất hiện trong kết quả.

**Các trường hợp đặc biệt:**

| Trường hợp | Cách xử lý |
|---|---|
| Số sao bằng 0 hoặc 6 | Bỏ qua |
| Số sao bằng 4.5 | Bỏ qua |
| Số sao là chuỗi `"5"` | Bỏ qua |
| Tài xế không có đánh giá | `(None, 0)` |
| Tài xế chỉ có 1–2 đánh giá | Không cảnh báo |
| Mã `tx1001` | Chuẩn hóa thành `TX1001` |
| Tài xế không nằm trong `drivers` | Không đưa vào kết quả |
| Có 200.000 đánh giá | Sử dụng V2 để tối ưu thời gian |

---

## 2. Giải pháp 1 – Duyệt danh sách đánh giá theo từng tài xế

### Ý tưởng

Với mỗi tài xế trong danh sách `drivers`, duyệt toàn bộ danh sách `ratings` để tìm những đánh giá thuộc tài xế đó. Mỗi đánh giá phải được chuẩn hóa mã tài xế và kiểm tra số sao hợp lệ trước khi cộng vào tổng.

Sau khi duyệt xong, tính trung bình nếu có đánh giá hợp lệ. Nếu không có đánh giá thì trả về `(None, 0)`.

Đây là cách tiếp cận trực tiếp, dễ hiểu nhưng phải duyệt lại toàn bộ danh sách đánh giá nhiều lần.

### Minh họa trên ví dụ

Sử dụng dữ liệu gồm 12 đánh giá:

```python
ratings = [
    ("tx1001", 5),
    ("TX1002", 3),
    ("TX1003", 4),
    ("TX1001", 4),
    ("TX1002", 3),
    ("TX1003", 4),
    ("TX1001", 5),
    ("TX1002", 4),
    ("TX1003", 3),
    ("TX1004", 0),
    ("TX1001", "5"),
    ("TX9999", 2)
]

drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
threshold = 4.0
```

**Quá trình thực hiện:**

- Tài xế TX1001: duyệt 12 đánh giá, tìm được 3 đánh giá hợp lệ là 5, 4, 5. Tổng = 14, số lượng = 3, trung bình = 4.67.
- Tài xế TX1002: duyệt lại 12 đánh giá, tìm được 3 đánh giá hợp lệ là 3, 3, 4. Tổng = 10, số lượng = 3, trung bình = 3.33.
- Tài xế TX1003: duyệt lại 12 đánh giá, tìm được 3 đánh giá hợp lệ là 4, 4, 3. Tổng = 11, số lượng = 3, trung bình = 3.67.
- Tài xế TX1004: duyệt lại 12 đánh giá nhưng không có đánh giá hợp lệ. Kết quả = `(None, 0)`.

Kết quả:

```python
{
    'TX1001': (4.67, 3),
    'TX1002': (3.33, 3),
    'TX1003': (3.67, 3),
    'TX1004': (None, 0)
}
```

### Mã giả

```text
HÀM averages_v1(ratings, drivers):

    result = dictionary rỗng

    CHO MỖI driver TRONG drivers:

        total = 0
        count = 0

        CHO MỖI rating TRONG ratings:

            driver_code = normalize(rating.mã_tài_xế)
            stars = rating.số_sao

            NẾU driver_code == normalize(driver)
               VÀ is_valid_stars(stars):

                total = total + stars
                count = count + 1

        NẾU count > 0:
            average = round(total / count, 2)
        NGƯỢC LẠI:
            average = None

        result[normalize(driver)] = (average, count)

    TRẢ VỀ result
```

**Độ phức tạp:**

- Thời gian: `O(n × k)` vì mỗi tài xế phải duyệt toàn bộ danh sách đánh giá.
- Bộ nhớ phụ: `O(k)` nếu tính cả Dictionary kết quả; ngoài kết quả chỉ cần `O(1)` biến tạm.

Trong đó:
- `n`: Số lượng đánh giá.
- `k`: Số lượng tài xế cần xét.

---

## 3. Giải pháp 2 – Sử dụng Dictionary để tổng hợp một lần

### Ý tưởng

Khởi tạo một Dictionary chứa các tài xế cần xét, mỗi tài xế có tổng số sao và số lượng đánh giá ban đầu bằng 0. Sau đó chỉ duyệt danh sách `ratings` một lần, chuẩn hóa mã tài xế, kiểm tra số sao hợp lệ và cập nhật trực tiếp vào Dictionary.

Sau khi duyệt xong, tính trung bình cho từng tài xế theo thứ tự ban đầu của `drivers`. Cách này tránh việc duyệt lại toàn bộ danh sách đánh giá cho từng tài xế.

### Minh họa trên ví dụ

Sử dụng cùng bộ dữ liệu 12 đánh giá ở giải pháp 1.

**Quá trình thực hiện:**

1. Khởi tạo Dictionary:

```python
{
    "TX1001": [0, 0],
    "TX1002": [0, 0],
    "TX1003": [0, 0],
    "TX1004": [0, 0]
}
```

Trong đó, mỗi cặp `[tổng số sao, số đánh giá]`.

2. Duyệt lần lượt 12 đánh giá:

- TX1001 nhận 5 sao: cập nhật `[5, 1]`.
- TX1002 nhận 3 sao: cập nhật `[3, 1]`.
- TX1003 nhận 4 sao: cập nhật `[4, 1]`.
- TX1001 nhận 4 sao: cập nhật `[9, 2]`.
- TX1002 nhận 3 sao: cập nhật `[6, 2]`.
- TX1003 nhận 4 sao: cập nhật `[8, 2]`.
- TX1001 nhận 5 sao: cập nhật `[14, 3]`.
- TX1002 nhận 4 sao: cập nhật `[10, 3]`.
- TX1003 nhận 3 sao: cập nhật `[11, 3]`.
- TX1004 nhận 0 sao: bỏ qua vì không hợp lệ.
- TX1001 nhận `"5"`: bỏ qua vì không hợp lệ.
- TX9999 nhận 2 sao: bỏ qua vì không thuộc danh sách tài xế cần xét.

3. Tính trung bình:

```python
{
    "TX1001": (4.67, 3),
    "TX1002": (3.33, 3),
    "TX1003": (3.67, 3),
    "TX1004": (None, 0)
}
```

### Mã giả

```text
HÀM averages_v2(ratings, drivers):

    totals = dictionary rỗng

    CHO MỖI driver TRONG drivers:
        totals[normalize(driver)] = [0, 0]

    CHO MỖI rating TRONG ratings:

        driver_code = normalize(rating.mã_tài_xế)
        stars = rating.số_sao

        NẾU is_valid_stars(stars)
           VÀ driver_code CÓ TRONG totals:

            totals[driver_code][0] += stars
            totals[driver_code][1] += 1

    result = dictionary rỗng

    CHO MỖI driver TRONG drivers:

        code = normalize(driver)
        total = totals[code][0]
        count = totals[code][1]

        NẾU count > 0:
            average = round(total / count, 2)
        NGƯỢC LẠI:
            average = None

        result[code] = (average, count)

    TRẢ VỀ result
```

**Độ phức tạp:**

- Thời gian: `O(n + k)` trung bình, do khởi tạo Dictionary, duyệt đánh giá một lần và tính kết quả theo danh sách tài xế.
- Bộ nhớ phụ: `O(k)` để lưu tổng số sao, số lượt đánh giá và kết quả.

Trong đó:
- `n`: Số lượng đánh giá.
- `k`: Số lượng tài xế cần xét.

---

## 4. Đo thời gian và số thao tác

### Phương pháp đo

Sử dụng thư viện `timeit` của Python để đo thời gian thực hiện hai giải pháp.

Mỗi kích thước dữ liệu được đo với:
- 10.000 đánh giá và 1.000 tài xế.
- 20.000 đánh giá và 2.000 tài xế.
- 40.000 đánh giá và 4.000 tài xế.

Dữ liệu kiểm thử được tạo trước khi đo để không tính thời gian khởi tạo dữ liệu vào thời gian chạy thuật toán.

Sử dụng `timeit.repeat()` và lấy thời gian trung bình của nhiều lần thực hiện để giảm ảnh hưởng của các yếu tố bên ngoài.

### Bảng kết quả đo

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---:|---:|---:|---:|
| 10.000 đánh giá, 1.000 tài xế | Đo thực tế | Đo thực tế | 10.000.000 | 10.000 |
| 20.000 đánh giá, 2.000 tài xế | Đo thực tế | Đo thực tế | 40.000.000 | 20.000 |
| 40.000 đánh giá, 4.000 tài xế | Đo thực tế | Đo thực tế | 160.000.000 | 40.000 |

**Giải thích cách đếm phép so sánh:**

- GP1: Mỗi tài xế phải so sánh mã của mình với toàn bộ `n` đánh giá. Tổng số phép so sánh mã là `n × k`.
- GP2: Mỗi đánh giá hợp lệ về số sao thực hiện một lần kiểm tra mã tài xế trong Dictionary. Với dữ liệu giả định mọi đánh giá đều hợp lệ, số lần kiểm tra thành viên là `n`.

Lưu ý: Phép kiểm tra thành viên của Dictionary là tra cứu trung bình `O(1)`, không đồng nghĩa với việc bên trong Python chỉ thực hiện đúng một phép so sánh bằng. Bảng trên đếm thao tác kiểm tra thành viên ở mức thuật toán, không đếm các phép so sánh hash nội bộ.

### Phiên bản Python và máy đo

Ghi thông tin thực tế từ môi trường chạy:

- Phiên bản Python: Điền kết quả `python --version`.
- Hệ điều hành: Windows.
- Máy đo: Laptop ThinkPad T14.
- CPU: Ghi model CPU thực tế.
- RAM: Ghi dung lượng RAM thực tế.

**Lệnh kiểm tra:**

```bash
python --version
```

Có thể dùng đoạn mã sau để đo thời gian:

```python
import timeit

# ratings và drivers được tạo trước khi đo.

time_v1 = timeit.repeat(
    lambda: averages_v1(ratings, drivers),
    repeat=5,
    number=1
)

time_v2 = timeit.repeat(
    lambda: averages_v2(ratings, drivers),
    repeat=5,
    number=1
)

print("V1:", min(time_v1))
print("V2:", min(time_v2))
```

Thực hiện riêng cho từng kích thước dữ liệu và ghi số đo thực tế vào bảng.

---

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | `O(n × k)` | `O(n + k)` trung bình |
| Bộ nhớ phụ (Big-O) | `O(k)` tính cả kết quả | `O(k)` |
| Kết quả đo | Thời gian tăng nhanh khi số tài xế và đánh giá cùng tăng | Thời gian tăng gần tuyến tính theo số đánh giá và tài xế |
| Dễ đọc, dễ bảo trì | Dễ hiểu vì xử lý từng tài xế độc lập | Cần hiểu cách sử dụng Dictionary nhưng logic tổng hợp rõ ràng |
| Phù hợp với bối cảnh | Không phù hợp với dữ liệu lớn do phải duyệt nhiều lần | Rất phù hợp vì chỉ duyệt danh sách đánh giá một lần |

### Giải pháp được chọn và lý do

Chọn **giải pháp 2 – Sử dụng Dictionary để tổng hợp một lần** cho hàm `warning_lines()`.

Lý do:

1. **Tốc độ:** V2 có độ phức tạp `O(n + k)`, tốt hơn nhiều so với `O(n × k)` của V1. Với 200.000 đánh giá và 20.000 tài xế, V1 có thể phải thực hiện khoảng 4 tỷ phép so sánh mã tài xế, trong khi V2 chỉ cần 200.000 lần kiểm tra thành viên Dictionary ở trường hợp mọi đánh giá đều hợp lệ.
2. **Tiết kiệm thời gian:** V2 chỉ duyệt danh sách đánh giá một lần, phù hợp với yêu cầu xử lý dữ liệu lớn trong vòng 2 giây.
3. **Dễ mở rộng:** Có thể bổ sung thêm các thống kê khác như tổng số đánh giá, số sao cao nhất hoặc thấp nhất mà không cần duyệt lại toàn bộ danh sách nhiều lần.
4. **Đảm bảo tính đúng đắn:** Hai giải pháp đều sử dụng cùng quy tắc chuẩn hóa mã tài xế và kiểm tra số sao hợp lệ, do đó cho kết quả giống nhau.
5. **Bộ nhớ:** Cả hai đều sử dụng `O(k)` bộ nhớ phụ, nên V2 không phải đánh đổi quá nhiều bộ nhớ để đạt tốc độ tốt hơn.

Vì vậy, V2 là lựa chọn phù hợp nhất với hệ thống Xanh SM khi cần xử lý hàng trăm nghìn đánh giá mỗi tuần.

---

## 6. Chạy tay

Sử dụng bộ dữ liệu 12 đánh giá đã nêu ở phần 2 và phần 3.

### 6.1. Giải pháp 1

Giải pháp 1 duyệt toàn bộ 12 đánh giá cho từng tài xế.

| Bước | Tài xế đang xét | Tổng số sao | Số đánh giá hợp lệ | Trung bình |
|---|---|---:|---:|---:|
| 1 | TX1001 | 14 | 3 | 4.67 |
| 2 | TX1002 | 10 | 3 | 3.33 |
| 3 | TX1003 | 11 | 3 | 3.67 |
| 4 | TX1004 | 0 | 0 | None |

**Số lần duyệt danh sách đánh giá:** 4 lần.

Mỗi lần duyệt có 12 đánh giá, do đó tổng cộng:

`4 × 12 = 48` lượt kiểm tra mã tài xế.

### 6.2. Giải pháp 2

Giải pháp 2 chỉ duyệt danh sách đánh giá một lần và cập nhật Dictionary sau mỗi đánh giá hợp lệ.

Ký hiệu trạng thái: `Tổng số sao / Số đánh giá hợp lệ`.

| Bước | Đánh giá đang xử lý | TX1001 | TX1002 | TX1003 | TX1004 |
|---|---|---|---|---|---|
| Ban đầu | Khởi tạo | 0/0 | 0/0 | 0/0 | 0/0 |
| 1 | TX1001 - 5 sao | 5/1 | 0/0 | 0/0 | 0/0 |
| 2 | TX1002 - 3 sao | 5/1 | 3/1 | 0/0 | 0/0 |
| 3 | TX1003 - 4 sao | 5/1 | 3/1 | 4/1 | 0/0 |
| 4 | TX1001 - 4 sao | 9/2 | 3/1 | 4/1 | 0/0 |
| 5 | TX1002 - 3 sao | 9/2 | 6/2 | 4/1 | 0/0 |
| 6 | TX1003 - 4 sao | 9/2 | 6/2 | 8/2 | 0/0 |
| 7 | TX1001 - 5 sao | 14/3 | 6/2 | 8/2 | 0/0 |
| 8 | TX1002 - 4 sao | 14/3 | 10/3 | 8/2 | 0/0 |
| 9 | TX1003 - 3 sao | 14/3 | 10/3 | 11/3 | 0/0 |
| 10 | TX1004 - 0 sao (loại) | 14/3 | 10/3 | 11/3 | 0/0 |
| 11 | TX1001 - "5" (loại) | 14/3 | 10/3 | 11/3 | 0/0 |
| 12 | TX9999 - 2 sao (ngoài danh sách) | 14/3 | 10/3 | 11/3 | 0/0 |

**Số lần duyệt danh sách đánh giá:** 1 lần.

**Số lần kiểm tra thành viên Dictionary:** 10 lần, do có 10 đánh giá hợp lệ về số sao; bao gồm cả đánh giá của TX9999 không thuộc danh sách cần xét.

### 6.3. Tổng kết số phép so sánh

| Nội dung | Giải pháp 1 | Giải pháp 2 |
|---|---:|---:|
| Số tài xế cần xét | 4 | 4 |
| Số đánh giá | 12 | 12 |
| Số lần duyệt danh sách | 4 | 1 |
| Số phép so sánh mã / kiểm tra thành viên | 48 | 10 |

**Kết luận chạy tay:**

Hai giải pháp đều cho kết quả giống nhau:

```python
{
    'TX1001': (4.67, 3),
    'TX1002': (3.33, 3),
    'TX1003': (3.67, 3),
    'TX1004': (None, 0)
}
```

Với `threshold = 4.0`, kết quả cảnh báo:

```text
TX1002: 3.33 sao (3 đánh giá) - cần nhắc nhở
TX1003: 3.67 sao (3 đánh giá) - cần nhắc nhở
```

Qua quá trình chạy tay có thể thấy giải pháp 2 chỉ cần duyệt dữ liệu một lần, trong khi giải pháp 1 phải duyệt lại toàn bộ danh sách cho từng tài xế. Vì vậy, giải pháp 2 có hiệu quả tốt hơn khi xử lý dữ liệu lớn.