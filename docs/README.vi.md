# RunWitness

> Public beta: xem [README chính](../README.md), [GitHub prerelease](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1) và [báo cáo publication](PUBLIC-RELEASE-REPORT.vi.md). Phần mô tả nghiệm thu cục bộ bên dưới là lịch sử trước publication.

RunWitness hỗ trợ điều tra sự cố chuỗi cung ứng GitHub Actions: dựng lại bằng chứng lịch sử, kiểm tra partial rerun, ưu tiên lead và bàn giao bundle có thể kiểm chứng ngoại tuyến.

Bản chuẩn bị hiện tại là **0.1.0-beta.1**. Lead có thể cho biết nguồn báo cáo SHA liên quan hoặc một bước đáng kiểm tra. Nó không chứng minh mã Action đã thực sự chạy. Authenticated execution vẫn **NOT DEMONSTRATED**; không dùng số lead chính xác để thay cho chỉ tiêu đó.

Từ thư mục mã nguồn, dùng PowerShell:

```powershell
go build -trimpath -buildvcs=false -o runwitness.exe ./cmd/runwitness
.\runwitness.exe doctor --offline
.\runwitness.exe demo --offline --output demo-case
.\runwitness.exe triage demo-case
.\runwitness.exe gaps demo-case
$digest = (Get-FileHash demo-case/manifest.json -Algorithm SHA256).Hash.ToLower()
.\runwitness.exe verify demo-case --strict --digest $digest
```

Chọn thư mục đầu ra mới. Demo synthetic không cần token hoặc Internet, gồm attempt đầu có SHA liên quan, partial rerun thiếu job đó, downloaded-but-skipped, log thiếu và SHA mâu thuẫn. Trên Linux, build với -o runwitness rồi gọi ./runwitness.

Khi điều tra repository được phép truy cập, cấp GH_TOKEN hoặc GITHUB_TOKEN qua môi trường với quyền đọc Actions và Contents. Dùng collect, triage, explain, coverage, gaps, export và verify theo [README](../README.md) và [CLI reference](cli-reference.md). Lưu digest của manifest qua kênh độc lập trước khi bàn giao. Tính toàn vẹn của bundle không chứng minh tính xác thực của log gốc.

Xem [báo cáo sản phẩm cuối](FINAL-PRODUCT-REPORT.vi.md), [phạm vi](product-scope.md), [cài đặt](installation.md), [giới hạn xác thực runtime](research/authenticated-runtime-evidence.md), [hồ sơ gate cũ](research/original-gates-disposition.md) và [bản README trước đây](research/README.vi-before-product.txt). Không có GitHub Release hoặc lần push mã nguồn chính nào được thực hiện trong lượt chuẩn bị này.
