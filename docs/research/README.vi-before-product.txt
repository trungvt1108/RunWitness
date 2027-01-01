# RunWitness

**Đã chạy Phase 2 trên GitHub.** Xem [báo cáo nghiệm thu](research/phase2-results.vi.md) và [bản ghi CLI mới](media/phase2.gif). Bản phát triển nhận đúng 48/52 lần vào main A trong lab. Bộ đánh giá độc lập có 48 kết luận âm thiếu căn cứ. Không dùng các kết luận đó để loại trừ phơi nhiễm. Các con số đã công bố ở phần gốc thuộc vòng đầu.

RunWitness là công cụ dòng lệnh viết bằng Go để điều tra sự cố chuỗi cung ứng trên GitHub Actions. Công cụ đối chiếu từng lần chạy lại với thông tin tải Action, trạng thái step và mã commit trong danh sách sự cố. Báo cáo chỉ rõ dữ liệu nào bị thiếu hoặc mâu thuẫn.

Ví dụ, lần chạy đầu có thể đã thực thi một Action bị ảnh hưởng. Khi chỉ chạy lại những job lỗi, job chứa Action đó có thể biến mất khỏi lần gần nhất. Ngược lại, runner có thể đã chuẩn bị Action nhưng bỏ qua bước chính.

## Chạy thử ngoại tuyến

Từ thư mục mã nguồn, dùng Go 1.26 trở lên để biên dịch. Lần build đầu có thể cần tải phiên bản công cụ ghi trong [go.mod](../go.mod) và thư viện YAML. Sau khi build, bản chạy độc lập có sẵn dữ liệu mô phỏng, không cần token hay Docker.

**Windows PowerShell**

```powershell
go build -o runwitness.exe ./cmd/runwitness
.\runwitness.exe demo --output first-case
.\runwitness.exe coverage first-case
.\runwitness.exe gaps first-case
.\runwitness.exe verify first-case --strict
```

**Linux**

```sh
go build -o runwitness ./cmd/runwitness
./runwitness demo --output first-case
./runwitness coverage first-case
./runwitness gaps first-case
./runwitness verify first-case --strict
```

Chọn thư mục mới cho mỗi lần chạy. Mở `first-case/report.html` trên máy. Bấm vào mã bằng chứng của một phát hiện để xem đường dẫn nguồn và thời điểm. Trong demo, hãy so sánh job của lần chạy đầu với lần chạy lại, sau đó kiểm tra bước bị bỏ qua, log bị thiếu và hai SHA mâu thuẫn. Demo cũng thử thay đổi một bản sao tạm để kiểm tra cơ chế phát hiện sai lệch.

## Điều tra kho mã được phép truy cập

Thay `OWNER/REPO` bằng kho mã của bạn. Các ví dụ sau giả định binary đã nằm trong PATH. Cấp quyền đọc Actions và Contents cho đúng kho mã qua biến môi trường `GH_TOKEN` hoặc `GITHUB_TOKEN`. Giữ thông tin xác thực ngoài dòng lệnh, log và báo cáo.

```sh
runwitness incidents list
runwitness collect --repo OWNER/REPO --incident tj-actions-2025 --output case-01
runwitness coverage case-01
runwitness gaps case-01
runwitness export case-01 --format html --output case-01.html
runwitness verify case-01 --strict
```

Mặc định quét tối đa 100 lượt chạy. Kiểm tra các khoảng trống trước khi kết luận. Bộ lọc thời gian áp dụng cho lúc tạo lượt chạy. Một lượt chạy tạo trước sự cố vẫn có thể được chạy lại trong thời gian xảy ra sự cố.

Lưu riêng SHA-256 của `manifest.json` do công cụ in ra khi thu thập. Khi kiểm chứng ở máy thứ hai, dùng `runwitness verify case-01 --strict --digest HEX` với giá trị đã lưu qua kênh tin cậy. Kiểm chứng thành công cho biết dữ liệu nhất quán với mốc đối chiếu. Mức độ đầy đủ và tính xác thực của dữ liệu ban đầu vẫn cần được đánh giá riêng.

## Cách đọc kết quả

* `KNOWN_BAD_EXECUTION` cho biết có bằng chứng runner vào giai đoạn xử lý Action khớp SHA trong định nghĩa sự cố. Cần kiểm tra thêm nhật ký truy cập và tài nguyên liên quan.
* `KNOWN_BAD_DOWNLOAD` cho biết runner đã chuẩn bị phiên bản liên quan. Việc thực thi còn chưa xác định.
* `SKIPPED_ACTION` áp dụng cho job hoặc giai đoạn cụ thể. Hãy kiểm tra cả pre, main và post.
* `POTENTIAL_EXPOSURE` là dấu hiệu cần điều tra thêm.
* `INCONCLUSIVE` hoặc `CONFLICTING_EVIDENCE` cho biết bằng chứng chưa đủ hoặc có mâu thuẫn.
* `NO_MATCH_OBSERVED` chỉ có ý nghĩa trong phạm vi dữ liệu và danh sách chỉ dấu đã kiểm tra.

Một cuộc điều tra có thể đồng thời phát hiện Action bị ảnh hưởng và thiếu log. Mẫu số `UNKNOWN` không thể dùng để tính phần trăm. Quyền khai báo, tên secret và thông tin môi trường không chứng minh đã xảy ra truy cập hay đánh cắp dữ liệu. Giữ kín cả gói bằng chứng và checkpoint.

Trong [thử nghiệm tổng hợp](../benchmarks/results/summary.md), tìm trên mọi lần chạy giúp phát hiện các trường hợp bị bỏ sót khi chỉ xét lần cuối. Tìm theo SHA cũng có thể đánh dấu cả bước bị bỏ qua. RunWitness còn nhiều trường hợp chưa thể kết luận, kể cả khi job bị hủy có đủ log. Cần xem số trường hợp chưa kết luận cùng precision và recall. Chưa chạy lab trên GitHub thật.

Xem [cú pháp và mã thoát](cli-reference.md), [hướng dẫn điều tra](investigation-guide.md), [hạn chế](limitations.md), [báo cáo nghiên cứu](research/final-report.vi.md) và [README tiếng Anh](../README.md).

[Báo cáo nghiệm thu](FINAL-ACCEPTANCE-REPORT.vi.md) · [Demo ngoại tuyến 26 giây](media/demo.gif)
