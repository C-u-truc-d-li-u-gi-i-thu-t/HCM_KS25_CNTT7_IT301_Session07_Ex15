# Phản biện mã AI: lọc bài trùng trong danh sách phát

## 1. Các bộ dữ liệu thử

`tail` dưới đây ghi giá trị của node mà con trỏ tail trỏ tới, kể cả khi node đó đã bị tách khỏi danh sách.

| Bộ | Dữ liệu | Kết quả đúng: số bỏ; danh sách; size; tail | Mã AI ban đầu | Sau khi sửa: hai vòng lặp / dùng set |
|---|---|---|---|---|
| 1 | `[A, A, A]` | `2; A -> None; 1; A` | Trả `1`; `A -> A -> None`; size `3`; tail `A`. Sai: bỏ sót bản trùng liền kề và size sai. | Cả hai: `2; A -> None; 1; A` |
| 2 | `[A, B, A]` | `1; A -> B -> None; 2; B` | Phát sinh `AttributeError` khi `runner` thành `None`; liên kết còn `A -> B`, size `3`, tail trỏ node `A` đã tách. Sai. | Cả hai: `1; A -> B -> None; 2; B` |
| 3 | `[Q, Q, Q, Q]` | `3; Q -> None; 1; Q` | Phát sinh `AttributeError`; liên kết còn `Q -> Q`, size `4`, tail trỏ node cuối đã tách. Sai. | Cả hai: `3; Q -> None; 1; Q` |
| 4 | `[A, B, C]` | `0; A -> B -> C -> None; 3; C` | `0; A -> B -> C -> None; 3; C`. Đúng. | Cả hai giữ nguyên kết quả đúng. |
| 5 | `[A]` | `0; A -> None; 1; A` | `0; A -> None; 1; A`. Đúng. | Cả hai giữ nguyên kết quả đúng. |
| 6 | `[X, Y, X, Z, Y]` | `2; X -> Y -> Z -> None; 3; Z` | Phát sinh `AttributeError` khi xóa `Y` cuối; liên kết còn `X -> Y -> Z`, size `5`, tail trỏ `Y` đã tách. Sai. | Cả hai: `2; X -> Y -> Z -> None; 3; Z` |

Kiểm tra nối tiếp sau khi lọc bộ `[A, B, A]`: cả hai hàm sau đó thêm `C` thành công, cho `A -> B -> C -> None`, `size = 3`, `tail = C`. Điều này xác nhận `tail.next` không còn trỏ vào node đã bị loại.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh trong mã AI | Nguyên nhân |
|---|---|---|---|
| Bỏ sót các bản trùng đứng liền nhau | `[A, A, A]` | `runner = runner.next` chạy cả sau khi vừa xóa | Sau khi gỡ node thứ hai, runner tiến sang node thứ ba thay vì kiểm tra lại node mới được nối vào sau runner. |
| Xóa node cuối làm chương trình lỗi và tail sai | `[A, B, A]` | `runner = runner.next`, rồi vòng `while runner.next is not None` | Xóa node cuối khiến `runner.next` thành `None`; lệnh tiến runner gán `None`, lần kiểm tra vòng lặp kế tiếp truy cập `runner.next`. Mã cũng không cập nhật `playlist.tail`. |
| `size` không phản ánh số node | `[A, A, A]` | Không có lệnh cập nhật `playlist.size` | Mỗi node bị gỡ phải làm size giảm một. |

### Chạy tay lỗi 1: bỏ sót trùng liền nhau

| Bước | current | runner | runner.next | Danh sách liên kết |
|---|---|---|---|---|
| Bắt đầu | node 1 (A) | node 1 (A) | node 2 (A) | `A1 -> A2 -> A3 -> None` |
| Điều kiện trùng đúng, gỡ A2 | node 1 (A) | node 1 (A) | nay là node 3 (A) | `A1 -> A3 -> None` |
| Lệnh tiến runner | node 1 (A) | node 3 (A) | `None` | `A1 -> A3 -> None` |
| Kết thúc lượt current này | chuyển đến A3 | — | — | A3 không còn node sau để kiểm tra; A3 vẫn là bản trùng |

### Chạy tay lỗi 2: xóa node cuối

| Bước | current | runner | runner.next | Trạng thái |
|---|---|---|---|---|
| Bắt đầu | A | A | B | Danh sách `A -> B -> A3`; tail = A3 |
| Đi tiếp | A | B | A3 | Chưa có gì thay đổi |
| Gỡ node trùng cuối | A | B | `None` | Danh sách `A -> B`; tail vẫn trỏ A3 đã tách |
| Lệnh tiến runner | A | `None` | — | `runner = runner.next` gán `None` |
| Kiểm tra vòng lặp | A | `None` | — | `runner.next` gây `AttributeError` |

### Chạy tay lỗi 3: size không giảm

Với `[A, A, A]`, mã AI chỉ chạy `removed += 1` khi gỡ A2, nhưng không thay đổi `playlist.size`. Kết thúc với hai node còn liên kết nhưng `size` vẫn là 3; đồng thời còn bỏ sót A3 như lỗi 1.

## 3. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã AI | Quyết định | Lý do |
|---|---|---|
| Hai vòng lặp `current`, `runner` | Giữ, điều chỉnh cách tiến runner | Ý tưởng so sánh mỗi node với các node phía sau vẫn đúng và dùng O(1) bộ nhớ phụ. Chỉ tiến runner khi không xóa node. |
| Lệnh gỡ node `runner.next = runner.next.next` | Giữ, bổ sung cập nhật trạng thái | Cần lưu node bị xóa để kiểm tra tail, giảm `size` và tăng biến đếm. |
| Lệnh `runner = runner.next` | Sửa | Đặt trong nhánh không trùng; sau khi xóa phải xét tiếp node mới nối sau runner. |
| Giá trị trả về `removed` | Giữ | Đây là số node thực sự đã loại bỏ. |
| Cập nhật `playlist.tail` và `playlist.size` | Bổ sung | Duy trì các bất biến của danh sách sau mỗi lần gỡ. |

## 4. Giải pháp thứ hai

**Ý tưởng:** Duyệt danh sách một lần và dùng set `seen` để ghi nhớ mã đã gặp. Giữ `previous` và `current`. Nếu mã hiện tại đã có trong set, nối `previous.next` qua node hiện tại, giảm size và cập nhật tail nếu đang xóa node cuối. Nếu chưa có, thêm mã vào set và tiến cả hai con trỏ.

**Mã giả:**

```text
seen = tập rỗng; previous = None; current = head; removed = 0
trong khi current khác None:
    nếu current.value có trong seen:
        lưu node hiện tại; current = current.next
        nối previous.next tới current; giảm size; tăng removed
        nếu node bị xóa là tail: tail = previous
    ngược lại:
        thêm current.value vào seen
        previous = current; current = current.next
đảm bảo tail.next là None (hoặc tail = None nếu danh sách rỗng)
trả removed
```

| Tiêu chí | Hai vòng lặp | Dùng set |
|---|---|---|
| Thời gian (Big-O) | O(n²) | O(n) trung bình |
| Bộ nhớ dùng thêm (Big-O) | O(1) | O(n) |
| Số lượt duyệt | Nhiều lượt từ mỗi node qua phần còn lại; tối đa khoảng n(n−1)/2 phép so sánh | Một lượt qua các node; tra cứu set trung bình O(1) mỗi node |
| Dễ đọc | Không cần cấu trúc phụ nhưng phải cẩn thận với hai con trỏ | Dễ diễn đạt theo quy tắc “đã gặp/chưa gặp”; cần hiểu set và hai con trỏ |
| Phù hợp với 100 / 10.000 bài | 100 bài vẫn ổn; 10.000 bài có thể tốn thời gian | Cả 100 và 10.000 bài đều phù hợp hơn; đổi lại dùng thêm bộ nhớ |

**Chọn cho bản chính thức:** dùng `remove_duplicates_fast` vì danh sách có thể dài; chi phí bộ nhớ O(n) hợp lý để giảm thời gian trung bình từ O(n²) xuống O(n). Bản hai vòng lặp vẫn được giữ để đối chiếu và dùng khi cần hạn chế bộ nhớ phụ.

## 5. Nhận xét về lời giải thích của AI

Nhận định độ phức tạp O(n²) và không dùng bộ nhớ phụ đáng kể là đúng với thuật toán hai vòng lặp (ngoài một số biến con trỏ, bộ nhớ phụ O(1)). Với 10.000 node khác nhau, vòng trong chạy tổng cộng `9.999 + 9.998 + ... + 1`, tức khoảng **49.995.000 lượt**. Có bản trùng thì số lượt có thể thấp hơn do node bị gỡ.

Ba test ban đầu chưa đủ để tin mã: chúng không kiểm tra các bản trùng liền nhau, việc xóa node cuối, tính đúng của `size`/`tail`, hay thêm node sau khi lọc. Test cần kiểm tra cả nội dung liên kết lẫn các metadata của danh sách.
