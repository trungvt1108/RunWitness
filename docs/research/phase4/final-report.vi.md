# RunWitness · Báo cáo nghiệm thu Phase 4

**Giữ 0.1.0-dev.4. Chưa đủ điều kiện chuẩn bị RC.** Đã hoàn tất 48 dispatch và 8 partial rerun được cấp quyền. Verdict mặc định đã rút cả 16 dương sai và 80 kết luận trái hợp đồng bằng chứng cũ về chưa đủ bằng chứng. Tuy nhiên, chưa có nguồn xác thực độc lập cho handler entry nên precision, recall và F1 dương forensic chưa thể chứng minh. Độ phủ kiểm thử cũng chưa đạt mục tiêu.

| Metric | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Status |
|---|---:|---:|---:|---:|---|
| 96 kết luận thiếu căn cứ trên bộ v2 | — | 96 | 0 | 0 | PASS |
| 16 dương sai mặc định trên lịch Phase3 | — | — | 16/125 | 0/16 còn lại | PASS hồi quy |
| 80 kết luận forensic trái hợp đồng cũ | — | — | 53 âm + 27 dương | 0/80 còn lại | PASS |
| Cleanup main giữ được dưới dạng nguồn báo cáo | — | 0/24 | 24/24 | 24/24 | PASS dữ kiện |
| Loại trừ khác repo trong scope trực tiếp | — | 0/48 | 48/48 | 48/48 | PASS |
| Quyết định mặc định trên v2 đủ căn cứ theo chuẩn cũ | — | 648/744 | 720/744 | 168/744 | PARTIAL, hợp đồng mạnh hơn |
| Quyết định trên 900 ca gốc | 397 | 572 | 572 | 65 | PARTIAL |
| Dương nguồn báo cáo được giữ, v2 | — | 351 | 375 | 375 | PASS dữ kiện, entry chưa xác thực |
| 311 lỗi unfinished_job còn lặp | 311 | 0 | 0 | 0 | PASS cấu trúc |
| Complete scope trong 311 ca đó | — | 311 | 311 | 47 | PARTIAL |
| Quần thể độc lập mới | — | 1.728 | 1.408 | 3 lượt × 480 | Không gộp các lượt |
| Mẫu cuối, kết luận thiếu căn cứ | — | — | — | 0 dương / 0 âm | PASS trong hợp đồng |
| Mẫu cuối, giữ lại bắt buộc | — | — | — | 435/435 | PASS |
| Mẫu cuối, negative recall | — | — | — | 45/45 | PASS |
| Mẫu cuối, quyết định trên ca đủ căn cứ | — | — | — | 45/45 | PASS |
| Mẫu cuối, quyết định trên mọi ca | — | — | — | 45/480 = 9,375% | Thông tin về observability |
| Precision / positive recall / F1 forensic | — | — | Theo mô hình step | NA / NA / NA | NOT DEMONSTRATED |
| Lượt hosted mới | — | 48 + 8 | 0 | 48 + 8 | PASS phạm vi được cấp |
| Toàn vẹn bản sửa lab | — | 100/100 | 100/100 | 100/100 | PASS |
| Tái lập 1.000 import | — | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | PASS hash và verify |
| Overall statement coverage | 84,3% | 80,7% | 80,0% | 79,6% | FAIL mục tiêu 85% |
| Analysis coverage | 100% | 93,2% | 88,0% | 88,7% | FAIL mục tiêu 95% |

[Raw và tổng hợp](../../../benchmarks/phase4/results/metrics.json) · [Hồi quy gốc](../../../benchmarks/phase4/results/original-release/summary.md) · [Ca lỗi cũ](../../../benchmarks/phase4/review/results-release) · [Mẫu cuối](../../../benchmarks/phase4/results/independent-v3-final/score.json) · [Kiểm thử](../../../benchmarks/phase4/checks-final) · [Giữ nguyên 3.275 tệp lịch sử](../../../benchmarks/phase4/control.json)

## 1. Mười sáu false positive

Mỗi ca đều có lịch thực thi không ghi nhận bất kỳ entry bị ảnh hưởng nào. Nguyên nhân gồm gán group ở cùng giây cho sai invocation, dùng counter stdout làm thứ tự đáng tin và nhầm revision giữa các use. Bản sửa giữ action, SHA, lifecycle, bước service, bằng chứng thuận/nghịch và các cách ghép. Nó không nâng những dữ kiện này thành entry xác thực. Cả 16 ca nay ABSTAIN. [Crosswalk đầy đủ](../../../benchmarks/phase4/review/results-release/false_positive_16.csv) · [Phân tích](root-cause-analysis.md)

## 2. Tám mươi khác biệt giữa mô hình

Trước đây step model giả định API success/failure chứng minh main dispatch, inventory đóng và resolution đủ đáng tin. Các giả định đó không được thỏa mãn trên 53 ca loại trừ và 27 ca dương của bộ cũ. Cả 80 nay ABSTAIN trong main_decision forensic. Kết quả giả định còn được lưu riêng ở conditional_main_dispatch, có nhãn chưa xác minh và không tham gia verdict mặc định. [80 ca](../../../benchmarks/phase4/review/results-release/cross_model_80.csv) · [Quy tắc chung](unified-verdict-model.md)

## 3–4. Hợp đồng kết luận và độ tin cậy

API báo cáo trạng thái service. Source lịch sử xác định khai báo tại revision. Plaintext log và group có thể chứa stdout do workflow điều khiển. SHA-256 chứng minh byte được giữ nguyên kể từ mốc đã tin cậy, không xác thực tác giả nội dung trước thu thập. Vì vậy execution=REPORTED giữ dấu vết nguồn báo cáo, còn source_trust và unresolved_assumptions giải thích giới hạn. Không có kênh entry độc lập được bịa thêm.

Exclusion chỉ áp dụng cho inventory lệnh gọi trực tiếp đã cung cấp. Nó cần đủ run, attempt, job, ledger service liên tục, ghép khai báo duy nhất và không có mâu thuẫn. Main skip không loại được pre/post đã chạy. Thiếu ordinal có thể che một hook. Mutable ref từ plaintext không tự đóng lịch sử phiên bản. [Threat model](evidence-trust-model.md) · [Nhất quán](cross-model-consistency.md)

## 5. Composite, post và nested

Đã truy vết cả bốn composite cũ tới source đúng SHA. Chúng chỉ khai báo hai shell echo, không có target action dependency trong source đó. Điều này chưa xác thực mọi tác động của shell. Đã lập bảng cho đủ 76 post records cũ. Metadata callback chỉ chứng minh khai báo; service row và marker thu bởi observer có phạm vi riêng.

Đợt mới có 88 pre, 80 main, 88 post và 8 composite entry theo observer, sau khi loại phần carried. Trường hợp main skip vẫn có pre/post thật, đồng thời stdout giả group main. Tám parent bị cancel vẫn có post service success; chưa chứng minh handler bị ngắt. Collector final giữ 40 main và 40 pre dạng nguồn báo cáo, không phát hành khẳng định entry forensic. Nested local nhiều cấp, hai caller và child matrix đã chạy thật. Nguồn ngoài repository và nested kết hợp partial rerun chưa được kiểm chứng tương đương. [Lifecycle](lifecycle-validation.md) · [Nested](nested-workflow-validation.md) · [Join với observer](../../../benchmarks/phase4/live/detector-join.csv)

## 6. Ba lần đánh giá độc lập được giữ riêng

Lượt một có 480/480 khớp oracle, sau đó review phát hiện lỗ hổng main skip/pre-post ngoài mẫu. Lượt hai đo được 15 âm thiếu căn cứ do thiếu ordinal trong 480 ca. Cả hai đã trở thành phản hồi phát triển và vẫn giữ đầy đủ binary pin, dự đoán và score gốc.

Sau bản sửa ledger liên tục, lượt ba có 435 giữ lại đúng và 45 âm đúng, không có kết luận thiếu căn cứ. Vòng validation 96 ca cũng khớp. Nhãn cuối chỉ được mở sau khi khóa đủ dự đoán. Bộ thứ ba dùng generator của tác giả độc lập với mẫu ngẫu nhiên bí mật mới, do tiến trình chính điều phối khi phiên tác giả không còn sẵn sàng. Tính độc lập về tổ chức yếu hơn hai vòng đầu. Custody dùng hash trên filesystem chung, chưa có cách ly kernel.

Không có ca đủ bằng chứng xác thực dương trong mô hình nguồn thực tế này. Các chỉ tiêu dương vì thế là NA, không được đánh dấu PASS. Channel có điều kiện vẫn dự đoán 15 main dương trong lịch không có main ở mẫu cuối. [Ba vòng và giới hạn](independent-evaluation.md) · [Giao thức cuối](../../../benchmarks/phase4/independent-v3/protocol.md)

## 7. GitHub Actions thật

Đã dùng đúng repository trungvt1108/runwitness-lab, runner Ubuntu tiêu chuẩn, dữ liệu và action vô hại. Có đúng 48 dispatch, 8 failed-job rerun, 8 yêu cầu cancel và không thêm run nào do cancel. Observer lưu 56 archive inventory và 96 receipt job active. Tám receipt có thời gian và body từ attempt trước, được giữ làm bối cảnh lịch sử.

Collector dùng 426 yêu cầu API, giữ 240 job gồm cả skipped. Digest của 96 job active khớp observer. Markers chỉ được ghép sau detector. Log và URL tải có khả năng cấp quyền nằm ngoài gói bàn giao. Không publish RunWitness chính. [Ledger](../../../benchmarks/phase4/live/mutations.jsonl) · [Observer seal](../../../benchmarks/phase4/live/observer-SEAL.sha256) · [Báo cáo](live-validation.md)

## 8–9. Precision, recall, coverage và an tâm sai

Trên mẫu cuối, negative recall và decidable coverage đều 100% với mẫu số 45. Tỷ lệ giữ lại trên toàn mẫu là 90,625%. Precision dương, recall dương và F1 forensic chưa có mẫu số đủ bằng chứng. Dương không quan sát được không biến thành true negative.

Theo nguyên nhãn thực thi của bộ 900 ca cũ, recall mặc định nay là 0/530, có 835 ca giữ lại và 65 âm. Đây là mức giảm khả năng kết luận thực thi cần công bố. Các lead nguồn báo cáo vẫn còn, bao gồm cả 375 ca dương v2 và 24 cleanup main. Scorer cũ giữ nguyên nên ghi 507 sai khác với kỳ vọng cũ. Cả 1.000 import vẫn verify đúng và tái lập hash. 100 phép sửa toàn vẹn bị phát hiện. Không có unfinished_job lặp ở 311 ca, nhưng chỉ 47/311 vẫn complete theo trust contract mới. Các mục tiêu cũ về decisiveness vì thế chưa được bảo toàn toàn bộ.

## 10. Hiệu năng và chất lượng

B5 lần đo này đạt 10,90 ca/s, median 84,08 ms, working set đỉnh 16.904.192 byte. Profile cho thấy chi phí chủ yếu ở OS calls, copy bộ nhớ, serialization, regex và SHA. Báo cáo lớn hơn làm tăng dung lượng và verify. Các lượt chia sẻ máy với workload khác nên không dùng số đo để tuyên bố tối ưu. Coverage chưa đạt cả hai mục tiêu. Đã chạy Windows/Linux amd64, race, vet, lint, govulncheck, fuzz, integration, cài sạch và kiểm tra ngoại tuyến. ARM64/macOS chỉ cross-build. [Profile và số đo](performance.md)

So sánh B1/B2 trên cùng 900 ca được chạy lại, giữ 200 và 214 false positive theo lịch cũ; verdict forensic hiện giữ lại nhiều hơn. Đã chạy lại hai CLI upstream được pin trên fixture loopback tương đương. B3 cho 8 hit ở 7 ID, B4 cho 15 hit ở 7 ID. Với pagination 101 parent, B3 dừng ở 100 và bỏ ID 201; B4 đọc đủ và thấy ID 201. Các công cụ này không có channel xác thực entry tương đương nên không có thứ hạng mới về authenticated execution. [Transcript mới](../../../benchmarks/phase4/results/competitors.json). [So sánh tương đương trong benchmark](../../../benchmarks/phase4/results/original-release/summary.md) · [Nghiên cứu công cụ](../competitor-e2e.md)

## 11–13. Phạm vi đã giải quyết và quyết định phát hành

Đã sửa các kết luận forensic thiếu căn cứ đã xác định, thống nhất sufficiency, giữ lịch sử gap, mở rộng nguồn nested local và hoàn tất ngân sách hosted được duyệt. Vẫn thiếu xác thực entry, telemetry ẩn, source ngoài quyền đọc, positive-performance validation và coverage. Không chuẩn bị RC. Giữ dev.4 cục bộ. [Cổng nghiệm thu](final-gates.md) · [Giới hạn](remaining-limitations.md)

## 14. Lệnh tái lập

Từ thư mục gốc, Python 3.12 bật assertions và Go 1.27.5. Lệnh cuối trả mã 1 theo quyết định release hiện tại.

```powershell
python benchmarks/phase4/check.py dist/v0.1.0-dev.4/runwitness-windows-amd64.exe
python benchmarks/phase4/live/verify.py
python benchmarks/phase4/metrics.py
python benchmarks/phase4/gates.py
python benchmarks/phase4/gates.py --require-rc
```

[Tất cả chỉ dẫn](../../../benchmarks/phase4/README.md) · [Nguồn/binary đã khóa](../../../benchmarks/phase4/candidate.json) · [Binary Windows](../../release/publication-audit.md#excluded-local-artifacts)
