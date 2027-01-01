# Báo cáo nghiệm thu RunWitness

## Quyết định Phase 4

Giữ 0.1.0-dev.4. Đã hoàn tất 48 dispatch và 8 rerun, xử lý 16 dương sai và 80 kết luận trái hợp đồng cũ. Khả năng xác thực dương và coverage còn thiếu. Xem [báo cáo đầy đủ](research/phase4/final-report.vi.md) và [cổng phát hành](research/phase4/final-gates.md).

## Quyết định Phase 3

Giữ 0.1.0-dev.3. Xem [báo cáo đầy đủ](research/phase3/final-report.vi.md) và [cổng nghiệm thu](research/phase3/final-gates.md). Bộ cũ đã sửa 96 kết luận thiếu căn cứ. Lỗi độc lập và quyền chạy GitHub mới còn chặn RC.

## Quyết định mới nhất · Phase 2

**PARTIAL · FAIL cổng RC.** [Báo cáo nghiệm thu giai đoạn 2](research/phase2-results.vi.md) thay thế quyết định phát hành bên dưới. Phần còn lại lưu kết quả gốc để đối chiếu. Mọi số liệu Phase 1 vẫn được đối chiếu riêng. Bản lưu trước cập nhật có trong [gói báo cáo](../benchmarks/phase2/v2/original-reports.zip).

| Hạng mục | Trạng thái | Điểm kiểm chứng |
| --- | --- | --- |
| Tái hiện gốc và phân loại 311 ca | PASS | [Dữ liệu ghép cặp](research/before-after.md) |
| Cải thiện hủy job và gán Action | PARTIAL | [Logic từng tình huống](research/cancellation-analysis.md), còn bốn ca gọi workflow con |
| Lịch sử và truy vấn lại | PARTIAL | [Ranh giới thật](research/live-lab-results.md), 4/56 archive chưa giải quyết |
| Kiểm tra độc lập | FAIL | 96 kết luận vượt chứng cứ, trong đó 48 âm |
| Lab 50–100 lượt | PASS | [48 dispatch và 8 retry](../benchmarks/phase2/v2/live/attempts.csv) |
| B3, B4 trong phạm vi hỗ trợ | PARTIAL | [Hai CLI đã chạy](research/competitor-e2e.md). B4 không nhận IOC của lab |
| Nền tảng thực thi | PARTIAL | Windows và Linux amd64 đạt. macOS và Linux arm64 NOT RUN |
| Kiểm tra toàn vẹn và tái lập | PASS | [Bản kê so sánh](../benchmarks/phase2/v2/metrics.json), [marker](../benchmarks/phase2/v2/live/jobs.csv) |
| Phát hành 0.1.0-rc.1 | BLOCKED | [Giới hạn và điều kiện mở lại](research/remaining-limitations.md) |

## Mốc lưu v1

**Ngày 31/12/2026 · Bản 0.1.0-dev · Trạng thái chung PARTIAL**

Có thể dùng bản ứng viên để thực hành điều tra ngoại tuyến, lưu kết quả và kiểm chứng chéo. Khâu xác thực trên runner GitHub thật còn mở. Trong 900 ca điều tra mô phỏng, công cụ đưa ra 397 quyết định. Với 503 ca còn lại, công cụ chưa đủ căn cứ để kết luận. Khi đọc kết quả cần xem đồng thời verdict, phạm vi thu thập và những ca không kết luận.

[Hướng dẫn tiếng Việt](README.vi.md) · [Bản ghi demo 26 giây](media/demo.gif) · [Ma trận nghiệm thu từng hạng mục](development/closure.md) · [Dữ liệu gốc](../benchmarks/release/raw.jsonl.gz)

## 1. Vấn đề và sản phẩm

Một nhóm ứng cứu có thể thấy SHA đã bị cảnh báo trong log chuẩn bị, dù bước chính bị bỏ qua. Họ cũng có thể chỉ xem lần chạy lại cuối và bỏ sót một job cũ. RunWitness giúp kiểm tra từng trường hợp theo repository, run, attempt, job, step, action và nguồn bằng chứng. Ví dụ ngoại tuyến có một lần chạy lại một phần, một bước bị bỏ qua, một log thiếu và một cặp SHA mâu thuẫn. Bản demo còn kiểm tra một bản sao đã chỉnh sửa so với digest được giữ trước đó. [Dữ liệu demo](../internal/cli/demo.go) · [Kết quả mong đợi](../tests/integration/demo.golden)

Nếu có `KNOWN_BAD_EXECUTION`, người điều tra đã quan sát được dấu hiệu bắt đầu handler tương ứng với phiên bản trong danh sách đã chọn. Cần kiểm tra thêm khả năng truy cập, hành vi và hậu quả. Nếu không tìm thấy bằng chứng, phải xét những lần chạy còn thiếu và mức hỗ trợ của parser. Một phát hiện dương tính vẫn có thể đi cùng trạng thái `INCOMPLETE`.

## 2. Kiến trúc và phần đã kiểm chứng

| Lớp | Cách thực hiện và bằng chứng |
| --- | --- |
| Thu thập | [Collector](../internal/collector/collect.go) dùng GET có giới hạn, phân trang, liệt kê attempt theo chỉ số, lấy job, bước, log, workflow lịch sử và tùy chọn đối chiếu ZIP. Checkpoint dùng lại từng run đã đáp ứng điều kiện. |
| Chuẩn hóa | [Parser Go](../internal/parser/parser.go) đọc YAML, giữ khai báo, tên secret tham chiếu, quyền khai báo, môi trường, dấu hiệu triển khai và xuất bản. Lọc dấu hiệu chuẩn bị và nhóm log có thời điểm. Không thực thi workflow. |
| Đối chiếu | [Bộ quyết định](../internal/analysis/analysis.go) liên kết repo, đường dẫn thành phần, ref, SHA trong setup, khoảng thời gian, handler và trạng thái step. Chấm riêng việc chạy, đối chiếu sự cố và độ đầy đủ. |
| Diễn giải | [Mô hình dữ liệu](evidence-model.md), [quy tắc](verdict-semantics.md), [mẫu số](coverage-semantics.md) và [schema](../schemas/report.schema.json) giải thích từng finding. Metadata quyền là khả năng cấu hình. Quyền có hiệu lực và tác động vẫn chưa rõ. |
| Xuất và đối soát | [Bundle](../internal/bundle/bundle.go) lưu source đã chuẩn hóa, bản định nghĩa, báo cáo JSON, Markdown, HTML tĩnh và manifest. Kiểm tra cấu trúc, ID, quan hệ, digest và tính lại kết quả. |
| Phần độc lập | [Verifier Python](../benchmarks/verify.py) tính lại các số đếm, chỉ số và bảng từ dữ liệu từng ca. Trình verify Go dùng chung máy phân tích khi tái tạo kết quả. |

Trong phạm vi cục bộ, đã kiểm tra hoạt động CLI, nhập mẫu, nhận dạng SHA lịch sử, vòng đời action, phân tách trạng thái skip, phát hiện khoảng trống trong danh sách run và tái lập trên các bundle thử nghiệm. Dữ liệu phụ thuộc vào lịch sử còn quan sát được. Việc khôi phục log đã mất, xác thực tuyệt đối runner và tính quyền hiệu dụng còn ngoài khả năng. [Kiến trúc chi tiết](architecture.md) · [Giới hạn](limitations.md)

## 3. Nghiên cứu và đối chiếu

Khảo sát năm sự cố liên quan tj-actions, reviewdog, Trivy, KICS và codfish. Đã đối chiếu 122 mục SHA của các thành phần action, kèm ngày rà soát, giới hạn và nguồn. Ví dụ, một danh sách tag Trivy có số dòng kiểm chứng được thấp hơn số thẻ công bố. Giữ nguyên khác biệt này trong tài liệu. Kiểm tra tag hiện tại dễ bỏ qua lịch sử. Xem [phạm vi và mốc thời gian](research/incident-analysis.md), [nguồn](research/references.md), [câu hỏi](research/problem-statement.md) và [phép thử ban đầu](research/hypothesis-validation.md).

Hai phép thử trên mã nguồn B3 và B4 ở các commit đã ghi lại đều phát hiện dấu tải xuống trong hai ví dụ có và thiếu nhóm handler. Một mẫu chỉ nhắc SHA cho kết quả khác nhau giữa hai matcher. **CLI B3/B4 toàn trình — NOT RUN.** Kết quả này chỉ so sánh các hàm dò trên năm đầu vào mà chúng hỗ trợ. Các kho mã khác đã xử lý từng phần như lịch sử, đồ thị phụ thuộc, SHA, log lỗi và inventory trước sự cố. Đóng góp của RunWitness là quy tắc gán sự kiện theo lần chạy có liên kết nguồn, báo khoảng trống và khả năng kiểm chứng lại cùng ca. [Bảng đối chiếu kèm lệnh và output](research/competitor-analysis.md) · [Đánh giá tính mới](research/novelty-assessment.md)

## 4. Kết quả và tiêu chí chấp nhận

Bộ dữ liệu đã khóa gồm 10 nhóm, mỗi nhóm 100 ca. Có 900 ca phân loại thực thi và 100 ca kiểm tra toàn vẹn. Seed 42. Chia 200 phát triển, 200 xác thực và 600 giữ lại theo cấu trúc. Các kết quả gộp dùng mỗi tình huống đúng một lần. Phiên bản phát hành thử dùng Go 1.27.5, được chạy lại trên cùng nhãn sau các sửa lỗi. [Giao thức](research/experimental-protocol.md) · [Kiểm toán artifact](research/benchmark-audit.md)

<!-- runwitness-benchmark -->
Trên 300 tình huống tổng hợp đủ bằng chứng trong tập giữ lại, precision đạt 100.00%, recall 100.00% và F1 100.00%, với 115 trường hợp không kết luận. Trên cả ba tập, tỷ lệ kết luận âm tính khi thiếu bằng chứng là 0/300 và số thay đổi phát hiện được so với mốc tin cậy là 100/100.

| Mục tiêu | Trạng thái | Kết quả đo được |
| --- | --- | --- |
| Precision và recall từ 99% khi đủ quan sát | PASS | 160/160 dương tính được gán đúng trên tập giữ lại. 25 ca âm tính có quyết định và 115 ca âm tính chưa kết luận. Khoảng Wilson 95% cho từng chỉ số là 97,66–100% |
| Không trấn an sai khi thiếu dữ liệu | PASS | 0/300 kết luận âm tính trên ca thiếu dữ liệu. Khoảng Wilson 95% cho tỷ lệ này có cận trên 1,26% |
| Nhận biết lần chạy thiếu | PASS | 25/25 khi biết trước số lần thử, CI 95% từ 86,68% đến 100% |
| Toàn vẹn theo digest tin cậy | PASS | 100/100 chỉnh sửa bị phát hiện. 20/20 trường hợp đã băm lại report vẫn bị phát hiện khi chỉ kiểm tra nội bộ |
| Tái lập ngoại tuyến | PASS | 1.000/1.000 bundle nguyên vẹn được chấp nhận và 1.000/1.000 lần nhập lại cho kết quả giống nhau |
| Lỗi thu thập có ghi nhận | PASS trong các phép thử | Cả 12 biến thể HTTP và 8 trường hợp phân trang đều có issue. Ledger vẫn giữ lại lần gặp 429 sau khi thử lại thành công. Xem [danh sách phép thử](development/checks/collector.txt) |
| Build và kiểm thử | PASS | Windows amd64, Linux amd64. Đã chạy race detector trên cả hai nền tảng. [Bằng chứng](development/validation.md) |

Điểm đánh giá áp dụng cho bộ kiểm thử đã định nghĩa. Dữ liệu tổng hợp có quy ước log rõ hơn log thực tế. Chưa thể coi 99% là mức bảo đảm ngoài hiện trường. Xem [bảng theo độ quan sát và khoảng tin cậy](../benchmarks/release/summary.md).

### Ma trận nhầm lẫn trên 900 ca

| Sự thật mô phỏng | Báo đã thực thi | Âm tính trong phạm vi | Không kết luận |
| --- | ---: | ---: | ---: |
| Có thực thi | 338 TP | 0 FN | 192 |
| Không thực thi | 0 FP | 59 TN | 311 |

Precision đạt 338/338. Recall đạt 338/530 hay 63,77%, tính cả **192 dương tính không kết luận** vào mẫu số. F1 đạt 77,88%. Trên các ca đã quyết định, FPR là 0/59, FNR là 0/338 và specificity là 59/59. Số ca bỏ ngỏ là 503/900, tỷ lệ đưa ra quyết định là 44,11%. 189/900 ca có đủ phạm vi theo công cụ. Có 403/900 verdict `INCONCLUSIVE`. Verdict về hành động và quyết định nhị phân của thí nghiệm khác nhau khi có mâu thuẫn hoặc thiếu dữ liệu. [Số đo và khoảng tin cậy](../benchmarks/release/metrics.json)

**Sai lệch về độ đầy đủ.** 311 ca có job bị hủy bị đánh dấu thiếu phạm vi dù lịch đã cung cấp đủ thông tin theo mô hình mô phỏng. Trong đó 136 ca vẫn có bằng chứng thực thi, 175 ca còn bỏ ngỏ. Quy tắc hiện tại bảo lưu khoảng trống cho mọi job bị hủy. Dữ liệu sinh biết trạng thái cuối cùng và công cụ chưa xác minh được giai đoạn dọn dẹp sau hủy. Danh sách sai lệch được giữ nguyên. Phiên bản sau cần kiểm tra riêng từng giai đoạn trên một bộ lab mới. [Sai lệch từng ca](../benchmarks/release/failures.json)

### So sánh và ablation

| Phương pháp | TP | FP | FN | Từ chối kết luận | Âm tính khi thiếu bằng chứng |
| --- | ---: | ---: | ---: | ---: | ---: |
| B0, YAML hiện tại | 332 | 243 | 198 | 0 | 109/300 |
| B1/A0, SHA lần cuối | 285 | 200 | 245 | 0 | 228/300 |
| B2/A1, SHA mọi log còn lại | 404 | 214 | 126 | 0 | 228/300 |
| A2, thêm bước | 404 | 94 | 126 | 0 | 228/300 |
| A3, thêm liên kết thực thi | 404 | 34 | 126 | 0 | 228/300 |
| A4, xét khoảng trống | 404 | 34 | 0 | 228 | 0/300 |
| B5/A5, CLI đầy đủ | 338 | 0 | 0 | 503 | 0/300 |

B1 bỏ sót toàn bộ 100 ca được thiết kế để lần chạy lại bỏ qua job đã chịu ảnh hưởng. B2 tìm được cả 100. Dùng sự kiện tải xuống để suy ra thực thi tạo cảnh báo sai ở cả 100 ca có bước bị bỏ qua. Các biến thể A0–A4 do người đánh giá xây dựng độc lập bằng Python. A5 dùng binary thật. B5 không kết luận ở 100 ca xung đột, trong đó có 66 ca dương tính. Việc giảm FP từ 34 xuống 0 đi kèm giảm TP từ 404 xuống 338. [Mã baseline](../benchmarks/baselines.py) · [Bảng theo lớp](../benchmarks/release/summary.md)

Công cụ liên kết đúng 1.253/1.253 lần gọi action có đủ dấu vết quan sát. Đây là chỉ số theo lần gọi. Chỉ số theo cuộc điều tra cần tính cả trường hợp không quan sát được. Khi không có mẫu số độc lập cho số step, ký hiệu `UNKNOWN` được giữ lại. Công cụ phát hiện 300/300 trường hợp thiếu bằng chứng có chủ đích và cả 100 ca mâu thuẫn. [Định nghĩa mẫu số](coverage-semantics.md)

### Hiệu năng

Trên Windows amd64, trung vị thời gian nhập và kiểm chứng một ca là 61,74 ms. Tổng thời gian các tiến trình đo trên 900 ca là 64,65 giây, tương ứng 13,92 ca/giây. Bộ nhớ cao nhất của một tiến trình quan sát được là 15.269.888 byte. Chi phí khởi tạo tiến trình, I/O và dựng báo cáo nằm trong phép đo. Benchmark quy mô lớn xử lý 100.000 job theo 100 lô riêng. Phân tích mất 0,962 giây, xuất bundle 16,44 giây và kiểm chứng 27,58 giây. Số yêu cầu đến máy chủ REST thử nghiệm giảm từ 39 yêu cầu xuống 2 khi dùng checkpoint. Không có số đo độ trễ GitHub thực. [Chi tiết](performance.md) · [Bản ghi gốc](../benchmarks/perf/windows.txt)

## 5. Kiểm thử và bảo mật

Windows đã chạy unit, contract, tích hợp, golden, CLI độc lập, fuzz ngắn, race, lint, vet và kiểm tra phụ thuộc. Linux amd64 chạy qua Docker, bao gồm race. Coverage câu lệnh của gói phân tích là 100%, tổng thể 84,3%. Thư viện chuẩn Go 1.27.4 bị báo bốn vấn đề, sau khi nâng lên 1.27.5 lần quét lại báo không phát hiện lỗ hổng. [Ghi nhận chất lượng](development/checks/quality.txt) · [Coverage](development/checks/coverage.txt) · [Review độc lập](research/independent-review.md)

Hai lỗi đã được xử lý khi review là gán nhầm component thư mục con và nhãn shell trùng tên bước vòng đời. Bộ kiểm thử còn chặn trường hợp một flag bị lấy làm giá trị khiến tùy chọn offline bị mất. Bộ thu thập chỉ gửi yêu cầu đọc, bỏ thông tin xác thực khi chuyển hướng tải log, kiểm tra ZIP trong bộ nhớ và từ chối đầu vào quá giới hạn. Lọc nhãn chỉ giảm rủi ro. Branch, tên job, người chạy, secret name và metadata môi trường có thể nhạy cảm. Cần bảo quản cả checkpoint. [Mô hình đe dọa](security/threat-model.md) · [Dữ liệu riêng tư](security/privacy.md)

Cơ chế SHA-256 và phát lại cho phép kiểm tra tính nhất quán từ dữ liệu đã chuẩn hóa. Phải bảo quản digest độc lập để phát hiện một bộ thay thế hoàn toàn nhất quán. Chưa có chứng thực nguồn runner, chữ ký hay phân tích mọi nội dung log gốc. Xem [ranh giới tin cậy](security/trust-boundaries.md) và [kiểm tra bằng chứng](security/evidence-integrity.md).

## 6. Cài đặt và chạy thử

Từ thư mục gốc, dùng Go theo [go.mod](../go.mod). Công cụ tự chọn Go 1.27.5 khi cần. Lần biên dịch đầu có thể tải module. Binary chạy demo ngoại tuyến. Chọn thư mục đích mới cho mỗi lần thử.

**Windows PowerShell**

```powershell
go build -o runwitness.exe ./cmd/runwitness
.\runwitness.exe demo --output demo-vi
.\runwitness.exe verify demo-vi --strict
Start-Process .\demo-vi\report.html
```

**Linux amd64**

```sh
go build -o runwitness ./cmd/runwitness
./runwitness demo --output demo-vi
./runwitness verify demo-vi --strict
```

Dùng `runwitness explain F-d45f2d36ace6c001 --bundle demo-vi` để xem run 1, attempt 1, job 100, step 2. Xem thêm [bản ghi lệnh](media/demo.cast), [đọc kết quả](README.vi.md) và [mã thoát](cli-reference.md).

### Điều tra kho mã của người dùng

Chọn đúng repository và quyền đọc Actions, Contents và Metadata. Cung cấp `GH_TOKEN` hoặc `GITHUB_TOKEN` qua môi trường của tiến trình điều tra. Ghi digest manifest mà CLI in ra vào nơi tin cậy tách biệt. Các ví dụ sau dùng binary trên PATH. Thay `OWNER/REPO` và `HEX` bằng phạm vi được phép và mốc đã giữ.

```sh
runwitness incidents list
runwitness collect --repo OWNER/REPO --incident tj-actions-2025 --archive --output case-01
runwitness coverage case-01
runwitness gaps case-01
runwitness export case-01 --format html --output case-01.html
runwitness verify case-01 --strict --digest HEX
```

Để chạy ngoại tuyến, hãy xem [biên bản kiểm tra binary Windows](development/checks/smoke.txt). Giới hạn thu thập mặc định là 100 run. Kiểm tra `expected_runs` và các gap. Chia khoảng tạo run bằng `--since` và `--until` nếu cần. Phải xét cả run cũ từng chạy lại trong thời gian có sự cố. Khi thấy alert và thiếu dữ liệu đồng thời, mã thoát là 3. Ghi rõ khả năng ảnh hưởng, bảo vệ log còn lại và đối chiếu với audit độc lập trước khi quy kết thiệt hại. [Quy trình](investigation-guide.md)

## 7. Nghiệm thu, phát hành và giới hạn còn lại

**Phase 1 archive · LIVE LAB — NOT RUN.** Workspace không có remote, chưa có repo lab cách ly được phê duyệt. Toàn bộ thao tác lập lịch được kiểm thử bằng phản hồi giả lập trong máy. Lab đã có 10 chế độ, 50 lượt dispatch mặc định, hai phiên bản action vô hại, kiểm tra workflow và đối chiếu ledger. Chưa có run thật để xác nhận hành vi partial rerun, ZIP, retention, pre/post và định dạng log. Các phép thử matcher B3/B4 chỉ đạt ở mức hàm. [Hướng dẫn lab](../lab/README.md)

Đã giải nén lại và đối chiếu [checksum của bản ứng viên](development/checks/binaries.txt). Binary Linux xác minh được bundle do Windows tạo và sinh cùng manifest khi chạy demo trong container ngắt mạng. Bản ứng viên nằm tại `dist/v0.1.0-dev`. Windows amd64 và Linux amd64 đã chạy. Linux arm64, macOS amd64 và macOS arm64 đã biên dịch chéo. SBOM và SHA256SUMS được tạo cục bộ. Hosted CI, upload, ký, tạo tag và phát hành công khai đều **NOT RUN**. Dự án dùng MIT do người triển khai chọn cho cây mã mới. Chủ sở hữu cần duyệt giấy phép, quyền công bố dữ liệu, chỉ báo và nguồn trước khi phát hành. [Chuẩn bị phát hành](../RELEASE.md) · [Trạng thái từng tiêu chí](development/closure.md)

Các hạng mục tiếp theo theo thứ tự ưu tiên là chạy lab có phê duyệt, lưu thời điểm và kết quả bước độc lập với bộ phát hiện, xác minh workflow của PR và reusable workflow, phân biệt phần job đã kết thúc với cleanup chưa quan sát được, rồi đánh giá trên runner và cấu trúc log chưa từng được dùng để phát triển. Cần thêm mức trần bộ nhớ toàn tiến trình cho ca lớn, xác nhận phân trang trên kho có biến động, rà soát lại các nguồn IOC chưa đủ đồng thuận và thử bản cài trực tiếp trên macOS.

## 8. Tài liệu và khả năng tái lập

| Mục đích | Vị trí |
| --- | --- |
| Bắt đầu | [README](../README.md), [hướng dẫn nhanh](quickstart.md), [CLI](cli-reference.md) |
| Mã điều tra | [Thu thập](../internal/collector/collect.go), [parser](../internal/parser/parser.go), [quy tắc](../internal/analysis/analysis.go), [kiểm chứng](../internal/bundle/bundle.go) |
| Incident và dữ liệu | [Sự cố](research/incident-analysis.md), [schema](evidence-model.md), [dữ liệu khóa](../benchmarks/corpus/lock.json) |
| Kiểm tra số liệu | [Dữ liệu gốc](../benchmarks/release/raw.jsonl.gz), [kết quả gộp](../benchmarks/release/summary.md), [sai lệch](../benchmarks/release/failures.json), [đối chiếu](development/checks/ledger.txt) |
| Nghiên cứu | [Báo cáo tiếng Việt](research/final-report.vi.md), [English](research/final-report.md), [tái lập](benchmark-reproduction.md) |
| Bảo mật và giới hạn | [Threat model](security/threat-model.md), [khó khăn còn lại](limitations.md), [cách xử lý lỗi](troubleshooting.md) |

```sh
go test ./...
go vet ./...
go run ./scripts/checkdocs
python benchmarks/dataset.py --check
python benchmarks/verify.py benchmarks/release --compare benchmarks/results
python benchmarks/check_release.py
```

Chi tiết cách kiểm tra các con số trong báo cáo nằm ở [hướng dẫn đối soát](research/claim-sources.md). Dùng thêm [trình kiểm tra bảng](../benchmarks/check_tables.py) để tính lại ma trận, các hàng ablation và kết quả đo theo quy mô.

Xem thêm [danh sách gói bàn giao](development/artifact-map.md) và [các bước kiểm thử](development/quality-gates.md).

## 9. English CV description

Built RunWitness, a Go forensic CLI for GitHub Actions incident response. Correlated setup resolutions with timed step evidence across historical reruns, surfaced missing telemetry, and implemented offline report replay with trusted digest checks. Evaluated the Windows CLI against 1,000 seeded scenarios, including 100 integrity trials. Achieved 100% precision and 63.77% execution recall across 900 synthetic investigations at 44.11% decision coverage. Tested on Windows and Linux amd64.

## 10. Câu hỏi phỏng vấn kỹ thuật

1. Vì sao phải truy vấn `attempts/{n}/jobs` khi một job chỉ xuất hiện ở lần đầu? Hãy giải thích bằng demo run 1.
2. Nếu hai step có biên thời gian chồng lấn thì vì sao cần từ chối gán group? Một job khác có cùng tên ảnh hưởng thế nào?
3. Runner in thông báo chuẩn bị trước thời điểm nào? Vì sao bước main có thể bị bỏ qua dù có SHA?
4. Phần nào của bằng chứng lịch sử khác nhau giữa event push và pull request? Khi nào `head_sha` dẫn đến nhầm workflow?
5. Vì sao HTTP 404 chưa xác nhận log hết hạn? Ledger giữ gì khi thử lại 429 thành công?
6. Khi nào số lượng bước phải để `UNKNOWN` ngay cả khi tất cả job đã tải được?
7. Người sửa báo cáo có thể băm lại manifest. Kiểm tra nào phát hiện được, và vai trò của mốc lưu bên ngoài là gì?
8. Tại sao 338 TP, 0 FN đã quyết định vẫn cho recall 63,77%? Nếu thay đổi mẫu số thì ảnh hưởng gì tới đội ứng cứu?
9. Làm sao thử lại job hủy mà vẫn giữ nguyên ground truth ban đầu?
10. Chia shard tác động thế nào đến thời gian replay và bộ nhớ? Vì sao không thể coi số đo 100.000 job là một case duy nhất?
11. Một workflow có `id-token: write` chứng minh được điều gì? Muốn xác nhận sử dụng OIDC cần loại telemetry độc lập nào?
12. Vì sao bộ phát lại dùng chung analyzer có thể giữ nguyên lỗi? Hãy thiết kế phép đối chiếu dựa trên ledger độc lập.
