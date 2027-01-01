# Nghiệm thu kỹ thuật RunWitness giai đoạn 2

**PARTIAL · Giữ bản phát triển 0.1.0-dev.2 · Chặn RC.** Điều tra viên có thể dùng kết quả để tìm job cần kiểm tra thêm. Những kết luận âm liên quan tới tên step trùng, ranh giới thời gian hoặc workflow gọi lại cần kiểm tra độc lập.

[Bảng trước và sau](before-after.md) · [Nghiên cứu tiếng Anh](phase2-results.md) · [Báo cáo lab](live-lab-results.md) · [Báo cáo đối thủ](competitor-e2e.md) · [Đánh giá chéo](phase2-review.md) · [Hạn chế còn lại](remaining-limitations.md)

[Bảng trạng thái và ngưỡng](phase2-gates.md) · [Bằng chứng theo từng chỉ số](before-after.md)

## 1. Xác minh số liệu gốc · PASS

Mình đã đọc lại 1.000 dòng đo ban đầu, đối chiếu nguồn sản xuất, mốc SHA-256 của binary đã đo và từng tệp trong gói nguồn. Tập gốc gồm 900 ca điều tra và 100 phép thử toàn vẹn. Kết quả khớp tiêu chí đầu vào. Có 338 dương đúng, 59 âm đúng và 503 ca chưa kết luận. Độ phủ câu lệnh gốc đạt 84,3% toàn bộ và 100% ở analysis. Trước giai đoạn hai, lab GitHub thật và phép thử toàn quy trình B3/B4 đều chưa hoàn thành.

[Mốc ban đầu](phase2-baseline.md), [mã nguồn gốc](../../benchmarks/phase2/v2/original-source.zip) và [báo cáo cũ](../../benchmarks/phase2/v2/original-reports.zip) cho phép tra lại bản trước chỉnh sửa. Tập sinh, đáp án, cách chấm, bảng lỗi, môi trường và dòng đo gốc được giữ nguyên. Khi dùng trình kiểm tra công bố cũ trực tiếp với bảng mới, nó phát hiện lệch câu dẫn kết quả trong tài liệu v1. [Trình kiểm tra kết hợp](../../benchmarks/phase2/check.py) nay đối chiếu từng bộ câu dẫn với đúng bảng và kiểm tra lại cả hai sổ đo.

## 2. Nguyên nhân và thay đổi · PASS trên hồi quy

[Cả 311 sai lệch](cancellation-analysis.md) đều có cùng điều kiện. Job đã có kết luận hủy, step cuối có kết quả và log, nhưng nhánh cũ vẫn báo job chưa hoàn tất. Trong đó 136 ca đã phát hiện đúng sự kiện, còn 175 ca âm đủ căn cứ bị bỏ ngỏ. Trên lần chạy mới, 311/311 khép được phạm vi lịch khai báo trong fixture. [Bảng đối chiếu](../../benchmarks/phase2/v2/crosswalk.csv) giữ ID, job, bước, nguyên nhân và kết quả hai lần. Không thay nhãn.

Engine tách trạng thái điều phối, kết luận từng bước, giai đoạn gọi, tình trạng log, bằng chứng ở job, độ đầy đủ với Action mục tiêu và giới hạn toàn vụ. Lỗi ở job khác còn hiện trong gap. Kết quả dương có chứng cứ trực tiếp vẫn được giữ. Không suy nguyên nhân hủy từ một chuỗi cancelled. Timeout và các nguyên nhân do chính sách có mô hình cục bộ. GitHub chỉ kiểm tra hủy trong handler và sau handler.

Attribution dùng run, attempt, job, ordinal, khai báo theo revision, SHA lúc chuẩn bị, số nhóm log và mốc thời gian. Finding có vị trí, dòng log, digest, quan sát trái chiều, giới hạn và bước kiểm tra tiếp theo. Tải Action không đủ chứng minh handler đã vào. Pre, main và post được đọc riêng. Chuỗi có hình thức giống log runner vẫn có thể do tiến trình không đáng tin in ra.

## 3. Bộ hồi quy cũ · PASS

<!-- phase2-regression -->
Trên 300 tình huống tổng hợp đủ bằng chứng trong tập giữ lại, precision đạt 100.00%, recall 100.00% và F1 100.00%, với 0 trường hợp không kết luận. Trên cả ba tập, tỷ lệ kết luận âm tính khi thiếu bằng chứng là 0/300 và số thay đổi phát hiện được so với mốc tin cậy là 100/100.

Dòng trên giữ quy ước công bố cho 300 ca đủ quan sát trong phần giữ lại của corpus cũ. Trên cả 500 ca đủ quan sát có 266 dương đúng, 234 âm đúng và không còn từ chối. Trên toàn bộ 900 ca, precision 338/338, recall 338/530 = 63,77%, F1 77,88%. Độ phủ quyết định tăng 397/900 → 572/900. Toàn bộ cải thiện đến từ việc lấy lại 175 âm tính. Không có thêm dương tính được phát hiện.

Trong 503 ca chưa kết luận trước đây, nhóm A có 175 ca khôi phục ngay. B có 99 ca có thể thử truy vấn lại bằng quyền đọc. C có 74 ca cần nguồn lưu độc lập. D có 55 ca thiếu thông tin chưa rõ khả năng khôi phục. E có 100 ca xung đột. Xem [lý do phân nhóm](failure-classification.md). Tỷ lệ từ chối tránh được từ 175/900 xuống 0/900 trên tập đã dùng để sửa. Vẫn còn 192 ca dương và 136 ca âm bỏ ngỏ. Phát hiện 25/25 attempt bị thiếu, 100/100 thay đổi so với digest tin cậy và phát lại đồng nhất 1.000/1.000. Thêm [100 bản sao bằng chứng thật bị sửa](../../benchmarks/phase2/v2/trusted-changes.json) bị từ chối, bao gồm 50 bản đã tính lại danh mục hash.

## 4. Bộ độc lập · FAIL

Tác nhân đánh giá riêng tạo lịch và bộ quy tắc kết luận. [Dữ liệu đã khóa](../../benchmarks/phase2/independent/seal.json) trước thay đổi sản xuất. [Fingerprint](../../benchmarks/phase2/v2/independent/candidate.json) của file thực thi dùng cho hồi quy, bộ độc lập và lab giống nhau. Cả 1.728 ca của 36 họ đều import, verify và replay thành công. Giữ toàn bộ đầu ra trước khi diễn giải, không điều chỉnh detector theo nhãn đã mở.

| Phép đo | Kết quả |
| --- | ---: |
| Khớp đủ ba trạng thái | 1.536/1.728 = 88,89% |
| Độ phủ quyết định trên tập độc lập | 744/1.728 = 43,06% |
| Precision so với sự kiện ẩn | 399/399 |
| Recall so với sự kiện ẩn | 399/807 = 49,44% |
| F1 so với sự kiện ẩn | 66,17% |
| Ca đủ căn cứ có quyết định | 648/744 = 87,10%, yêu cầu ≥95% |
| Recall ở ca đủ căn cứ | 351/375 = 93,60%, yêu cầu ≥99% |
| Tỷ lệ dương đủ căn cứ trên mọi dương đã khẳng định | 351/399 = 87,97% |
| Từ chối tránh được | 96/744 ca có thể quyết định |
| Từ chối phù hợp | 888/984 ca bắt buộc giữ lại |
| Âm tính thiếu căn cứ | 48/984, yêu cầu 0 |
| Chưa có quyết định | 984/1.728, gồm 408 dương và 576 âm theo lịch ẩn |

[Bảng điểm từng ca](../../benchmarks/phase2/v2/independent/scores.csv) và [tổng hợp từng họ](../../benchmarks/phase2/v2/metrics.json) cho thấy hai nhóm có 24 kết luận âm và 24 kết luận dương thiếu căn cứ mỗi nhóm. Một nhóm có mốc thời gian sát biên, nhóm còn lại có label trùng. Chúng trùng sự thật ẩn nhưng không được oracle cho phép kết luận. Trong 96 lần bỏ ngỏ có thể tránh, 48 ca thuộc repo khác, 48 ca thuộc cleanup. Thước đo ba trạng thái tách lỗi thiếu căn cứ ra khỏi lỗi sai nhãn nhị phân. Mọi sửa đổi dựa vào quan sát này phải được đánh giá lại trên bộ độc lập mới.

## 5. Thử nghiệm GitHub Actions thật · PARTIAL

Đã hoàn tất 48 dispatch và 8 rerun trên [repo thử nghiệm](https://github.com/trungvt1108/runwitness-lab/actions), trong giới hạn 60. Mỗi chế độ lặp bốn lần. Chỉ dùng Ubuntu tiêu chuẩn công khai, ngân sách 0 USD. CLI đã chốt chạy trong 67,809 giây với 294 yêu cầu API. Thu được 56/56 attempt, 320/320 bản ghi job, 76/76 log job hoạt động và 52/56 archive được chấp nhận. Trung vị thời lượng job hoạt động là 4 giây. Báo cáo có 178 gap và trả mã 3.

Marker riêng xác nhận 52 lần vào main A và 24 lần vào main B, cộng bốn marker shell ở composite. Bộ nhận diện tìm thấy 48 main A đúng, không thêm lần A nào ngoài marker. Precision 48/48, recall 48/52 = 92,31%, F1 96%. Theo attempt có 40/44 dương được nhận ra. Cả 12 attempt không có main A vẫn có khoảng trống. Xét theo parent có 32/36 run dương được nhận ra. Bốn ca bỏ sót thuộc reusable workflow. Mỗi job lặp có hai chứng cứ riêng cho A và một cho B. Hủy ở bước sau và hủy trong main đều có bốn lượt. Không có dữ liệu về mã độc, quyền của token lúc chạy hoặc thiệt hại thực tế.

Bốn lần rerun job lỗi đều có hai job hoạt động trong phản hồi attempt 2. Mỗi ZIP mới nhất chỉ chứa một log tổng. Harness cũ giả định chỉ có job lỗi xuất hiện. Sau khi đối chiếu, kiểm tra cấu trúc vẫn báo lỗi thiếu archive. Dữ liệu đủ để bảo lưu mâu thuẫn. [Chi tiết 56 lượt và 320 job](live-lab-results.md) ghi cả những trường hợp bỏ ngỏ. Lọc theo giờ tạo không thấy lần chạy lại trong cửa sổ năm giây. Lọc theo giờ bắt đầu attempt tìm đúng attempt 2 và ghi lại năm attempt nằm ngoài phạm vi. Thử ngân sách hai yêu cầu ghi nhận thiếu dữ liệu. Resume tái sử dụng 40 run, thực hiện 66 yêu cầu và giữ nguyên bốn lỗi archive.

## 6. Cuộc thử toàn quy trình · PARTIAL

B3 và B4 chạy CLI từ tham số đầu vào, truy vấn API loopback, chuyển hướng, ZIP, phân trang tới báo cáo. B3 chạy thêm trên 48 ZIP mới nhất thực sự lấy từ lab. B3 nhận diện 36 parent, trong đó có bốn run tải rồi bỏ qua step. Bộ lọc riêng của lab nằm ngoài phạm vi B4. RunWitness đối chiếu thêm log gốc của 12 mẫu với metadata giả lập. [Pin, giấy phép, đầu ra, số truy vấn và thời gian](competitor-e2e.md) phân biệt kết quả dò chuỗi với bằng chứng thực thi.

## 7. Kiểm thử và chi phí · PARTIAL

Windows amd64 và Linux amd64 qua test, race, cài sạch, demo ngoại tuyến và verify. Đã chạy vet, lint, kiểm tra thư viện, fuzz log, ZIP và JSON, test tích hợp và kiểm tra schema. Độ phủ câu lệnh toàn cây là 80,7%, giảm 3,6 điểm phần trăm. Gói analysis đạt 93,2% trong lượt đo toàn dự án. Kiểm thử theo lô tới 100.000 job cho thấy chi phí lưu trữ và xác minh tăng. [Thời gian và bộ nhớ](before-after.md) gồm cả các kết quả giảm hiệu năng. Linux arm64 và macOS mới biên dịch chéo, chưa được xác minh khi chạy thật.

### Đối chiếu hiệu năng Windows

Thời gian dưới đây là tổng thời gian phân tích, lưu và xác minh theo lô, không gồm parse. Cột thông lượng đo riêng tốc độ parse. Bộ nhớ là mức heap cao nhất lấy mẫu, không phải tổng RAM tối đa. Mỗi ô số liệu ghi v1 → Phase 2. [Đo đối chứng](../../benchmarks/phase2/v2/checks/scale-control.txt) và [lần đo mới](../../benchmarks/phase2/v2/checks/scale-phase2.txt) chạy tuần tự, một lần mỗi phiên bản.

| Job | Phân tích + lưu + xác minh, giây | Job parse/giây | Heap mẫu, MB | Dung lượng, MB |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 0,096 → 0,143 | 30.791 → 13.117 | 4,64 → 6,62 | 0,72 → 1,00 |
| 1.000 | 0,319 → 0,523 | 27.957 → 16.010 | 23,20 → 34,33 | 7,11 → 9,88 |
| 10.000 | 3,254 → 4,599 | 30.046 → 31.533 | 38,70 → 47,35 | 71,93 → 99,81 |
| 100.000 | 38,164 → 42,986 | 23.993 → 29.038 | 38,91 → 56,55 | 724,39 → 1.004,11 |

Trên 1.000 ca ban đầu, trung vị thời gian CLI import kèm verify tăng từ 61,46 lên 88,37 ms. Mức working set cao nhất đã lấy mẫu tăng từ 15.269.888 lên 17.477.632 byte. Phép đo theo lô 100.000 job chia thành nhiều phần. Một vụ đơn lẻ vẫn có giới hạn độ phức tạp. Thử nghiệm cục bộ 4 parent và 8 attempt giữ mức 39 yêu cầu khi chạy lần đầu và 2 khi đọc lại checkpoint. Đợt hosted không có số đối chứng Phase 1.

## 8. Tự kiểm chứng từ thư mục gốc

```powershell
$rw = '.\dist\v0.1.0-dev.2\runwitness-windows-amd64.exe'
$case = 'benchmarks/phase2/v2/live/case'
& $rw doctor --offline
& $rw verify $case --strict --digest ccc7f7c76d8589e340b4bfead93e5b09c359fde88980fbd992d152747d7a9ebe
& $rw explain F-424ac49f8906a68a --bundle $case --json
& $rw coverage $case --json
& $rw gaps $case --json
& $rw report $case --format text
python benchmarks/phase2/check.py
python benchmarks/phase2/live.py
python benchmarks/phase2/preflight.py $rw
python benchmarks/phase2/integrity.py $rw
go test -count=1 ./...
```

[Manifest](../../benchmarks/phase2/v2/live/case/manifest.json) xác nhận tính nhất quán của bản chiếu với đúng binary, khi so với mốc lưu độc lập. Cất digest ở nơi người khác không thể đồng thời sửa cả hash và bundle. Lệnh analyze trả 3 do có dấu hiệu cùng khoảng trống. Lệnh verify có thể trả 0 trên chính bundle đó. [Kết quả từng lệnh](../../benchmarks/phase2/v2/checks/commands.json) có mã trả về và thời gian. Không cần token để phát lại.

### Nhật ký và trạng thái kiểm tra

Xem [bảng đo từng cổng](phase2-gates.md), [kết quả theo ID gốc](../../benchmarks/phase2/v2/crosswalk.csv), [các phép đo trên bộ giữ riêng](../../benchmarks/phase2/v2/independent/raw.jsonl.gz), [lệnh Windows](../../benchmarks/phase2/v2/checks/commands.json) và [các file kiểm tra](../../benchmarks/phase2/v2/checks). Cả 311 sai lệch ngoài dự kiến trên 900 ca điều tra đã hết. Nếu đếm cả 100 thao tác import trước khi sửa dữ liệu toàn vẹn, có thêm 73 thay đổi độ đầy đủ. Tổng số thay đổi trường này là 384/1.000. Số thay đổi quyết định của tập gốc là 198/1.000 lượt import, gồm 175 ca thực thi và 23 lượt import trong bài thử toàn vẹn. Các dòng integrity chỉ tính vào kết quả kiểm tra toàn vẹn. Phép đo độc lập chấm cả từ chối và lỗi quá tự tin. Cổng precision đủ quan sát đạt 351/351, nhưng 48 kết luận âm thiếu bằng chứng trên tập mới vẫn có thể khiến người trực bỏ qua điều tra cần thiết.

### Cách đọc quyết định trong báo cáo thật

Report có 320 dòng job và 178 gap. [Biên bản kiểm tra offline](../../benchmarks/phase2/v2/checks/hosted-verification.json) ghi lại cả năm phép thu thập. Verify nghiêm ngặt đối chiếu từng tệp với bảng băm và phát lại từ dữ liệu đã thu. Mốc digest riêng ở trên áp dụng cho bundle chính. Phần lớn lệnh có thể chạy trên dữ liệu chiếu ngay cả khi GitHub ngừng lưu log.

Trong 984 ca mà lịch độc lập yêu cầu bỏ ngỏ, 48 kết luận âm và 48 kết luận dương đều vượt quá bằng chứng. Nguy cơ thực tế là chốt sự cố khi cần xem thêm một handler trong cùng job. Cần xác minh thành phần, quyền đọc và nguồn gốc của log trước khi quyết định thu hẹp phạm vi. Với ca trùng tên, kiểm tra bản ghi độc lập theo ordinal và stage. Với ca sát ranh giới, lưu timestamp có độ phân giải cao trước khi kết luận.

### Kiểm tra độc lập gói bàn giao

[Bản kê cục bộ](../../benchmarks/phase2/v2/checks/preflight.txt) ghi các lệnh đã chạy lại thành công. Trên Windows, dùng `Get-FileHash` so với tệp SHA256SUMS lưu riêng trước khi chạy. Giải nén toàn bộ, mở PowerShell ở thư mục có go.mod và làm theo [hướng dẫn kiểm chứng](../../PHASE2.md). Trong gói mã nguồn thuần, đường dẫn dist xuất hiện sau khi giải nén thêm gói binary. Hãy giữ lại Windows executable đã đo để tái hiện phép thử thay đổi dữ liệu thật.

### Chỉ số trực tiếp cho người nhận ca trực

| Bằng chứng hiện có | Mức kết luận trên bộ đã đo | Việc cần kiểm tra |
| --- | --- | --- |
| Có log pre, main bị bỏ qua | Có thể vào mã pre | Tìm dấu riêng của main, không gộp hai giai đoạn |
| Đã tải SHA và sau đó bị hủy | Chuẩn bị phiên bản, chưa đủ kết luận mã đã chạy | So ordinal, thời gian, marker và kết luận từng step |
| Đã thấy vào main, log cleanup thiếu | Dương tính có khoảng trống | Tách ảnh hưởng thực tế và phạm vi quyền khỏi sự kiện vào handler |
| Hai job cùng tên hoặc cùng giây | Kết quả có thể quá tự tin | Xác minh cặp ID và bằng chứng thời điểm độc lập |
| ZIP thiếu so với danh sách job | Phạm vi chưa khép | Giữ cả hai nguồn, kiểm tra bản lưu từng lần thử |

## 9. Giá trị điều tra và điều kiện phát hành

Giá trị thực tế là nối bằng chứng theo lần thử, phân biệt tải, bỏ qua, vào handler và bị hủy, giữ thông tin trái chiều và phát lại ngoại tuyến. Khi điều tra sự cố, mình sẽ kiểm tra bản ghi của từng job, đối chiếu định danh với revision đã lưu và giữ vụ việc mở nếu thiếu nguồn. Kết quả hiện tại phù hợp để sàng lọc trong phạm vi có người xem xét. Một kết luận âm chưa đủ để miễn kiểm tra hệ thống trong sự cố thật.

[Biên bản cổng phát hành](../FINAL-ACCEPTANCE-REPORT.vi.md) giữ trạng thái development. Chưa phát hành lên GitHub, chưa tạo tag và chưa đẩy mã chính. Gói bàn giao chứa các binary cục bộ chưa ký. Phiên bản 0.1.0-rc.1 bị chặn.
