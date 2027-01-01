# RunWitness · Báo cáo nghiệm thu Phase 3

**Giữ 0.1.0-dev.3. Các cổng phát hành RC còn bị chặn.** Đã rút cả 96 kết luận thiếu căn cứ trên bộ cũ. Phép đo bước main trên bộ mới đạt ngưỡng đăng ký, nhưng kết luận handler mặc định vẫn có lỗi độc lập. Chưa có quyền cho dispatch GitHub bổ sung.

| Metric | Phase 1 | Phase 2 | Phase 3 | Status | Evidence |
|---|---:|---:|---:|---|---|
| Dương / âm thiếu căn cứ trên bộ v2 | — | 48 / 48 | 0 / 0 | PASS | [96 ca](../../../benchmarks/phase3/v3/audit/restraint-96.csv) |
| Cleanup dương được khôi phục | — | 0/24 | 24/24 | PASS | [Dòng đối chiếu](../../../benchmarks/phase3/v3/audit/cleanup-24.csv) |
| Loại trừ repo khác có căn cứ | — | 0/48 | 48/48 | PASS | [48 ca](../../../benchmarks/phase3/v3/audit/foreign-48.csv) |
| Precision / recall / F1, v2 decidable | — | 100% / 93,60% / 96,69% | 100% / 100% / 100% | PASS | [Ma trận](../../../benchmarks/phase3/v3/audit/counts.json) |
| Quyết định trên v2 decidable | — | 648/744 | 720/744 = 96,77% | PASS | [36 họ](../../../benchmarks/phase3/v3/audit/legacy-families.csv) |
| 311 lỗi hủy còn tồn tại | 311 | 0 | 0 | PASS | [311 ca](../../../benchmarks/phase3/v3/audit/cancel-311.csv) |
| Quyết định trên 900 ca gốc | 397 | 572 | 572 | PASS | [Hồi quy](../../../benchmarks/phase3/v3/regression/summary.md) |
| Đủ quan sát trên bộ gốc | — | 500/500 | 500/500 | PASS | Cùng bằng chứng |
| Main A theo mẫu số lab gốc | — | 48/52 | 44/52 literal, 48/52 enriched | PARTIAL | [320 job](../../../benchmarks/phase3/v3/audit/replay.csv) |
| Workflow con định danh được | — | 0/4 | 4/4 | PASS | [Caller/callee](../../../benchmarks/phase3/v3/audit/caller.csv) |
| Archive nguyên bản đầy đủ | — | 52/56 theo số lượng | 52/56 theo digest | PARTIAL | [Biên nhận](../../../benchmarks/phase3/v3/audit/archives.csv) |
| Job nhận gap archive | — | 320 | 24 | PASS | [Chủ sở hữu](../../../benchmarks/phase3/v3/audit/gaps.csv) |
| Holdout step precision | — | — | 471/471 | PASS theo mô hình | [Score](../../../benchmarks/phase3/v3/final/score.json) |
| Holdout step recall / F1 | — | — | 471/472 = 99,79% / 99,89% | PASS theo mô hình | Cùng score |
| Holdout decidable coverage | — | — | 996/1.005 = 99,10% | PASS theo mô hình | 471 dương, 525 âm |
| Holdout bắt buộc giữ lại | — | — | 403/403 | PASS theo mô hình | [Ma trận](../../../benchmarks/phase3/v3/final/matrix.csv) |
| Dương / âm thiếu căn cứ theo step | — | — | 0/471 và 0/525 | PASS theo mô hình | [Kết quả](../../../benchmarks/phase3/v3/final/closures.json) |
| Kết luận mặc định trái nghĩa vụ giữ lại main | — | — | 4/403 dương | PARTIAL | [Ca lỗi](../../../benchmarks/phase3/v3/audit/separate-estimands.csv) |
| Độ phủ câu lệnh / analysis | 84,3% / 100% | 80,7% / 93,2% | 80,0% / 88,0% | FAIL mục tiêu | [Kiểm thử](../../../benchmarks/phase3/v3/checks/quality.json) |
| Toàn vẹn | 100/100 | 100/100 | 100/100 tổng hợp, 100/100 sửa lab | PASS | [Mutants](../../../benchmarks/phase3/v3/trusted-changes.json) |
| Dispatch bổ sung | — | 48 + 8 retry | 0 | BLOCKED | [Quyền](live-validation.md) |

Dấu gạch biểu thị chưa đo trên cùng quần thể. [Bộ gốc](../../../benchmarks/release/summary.md) và [Phase 2](../phase2-results.vi.md) giữ nguyên dữ liệu, giao thức và nhãn. [136 tệp bất biến](../../../benchmarks/phase3/control.json) được kiểm tra lại.

**1–3.** Tên trùng và mốc giây giao nhau gây cả 96 kết luận thiếu căn cứ. Nay đều giữ lại. 24 ca cleanup có main độc lập được khôi phục, 24 ca cleanup âm vẫn thiếu chứng cứ post. 48 loại trừ repo khác chỉ áp dụng cho lệnh gọi trực tiếp đã kiểm kê. [Nguyên nhân](root-cause-analysis.md), [thời gian](evidence-restraint.md), [vòng đời](lifecycle-attribution.md).

**4–6.** Bốn job gọi workflow con được gắn với đúng revision và step main. Bốn ZIP attempt 2 chỉ chứa log của job chạy lại. Bốn job khác có ID mới nhưng thời gian và digest trùng attempt trước nên không chứng minh thực thi mới. Có 16 job bỏ qua cũng kết thúc trước attempt. Bốn gap từng có tọa độ bằng 0 và bị nhân lên 320 dòng. Nay mỗi gap kế thừa tới đúng sáu job. [Workflow](reusable-workflows.md), [gap](gap-ownership.md), [archive](archive-reconciliation.md).

**7–11.** Trên 1.728 ca cũ, có 375 dương, 345 âm và 1.008 giữ lại. 984 ca bắt buộc giữ lại đều đúng. Quyết định trên mọi ca đạt 41,67%. Recall theo lịch thực thi đầy đủ đạt 375/807 = 46,47%. Kết luận âm gây an tâm sai theo lịch v2 bằng 0. Trên 900 ca gốc vẫn có 338 dương, 234 âm, 328 giữ lại. Precision 100%, recall 63,77%, F1 77,88%. Trong 311 ca hủy đã sửa, 136 ca giữ dương và 175 ca giữ âm.

**12.** Bộ độc lập có 22 họ, 110 validation và 1.408 holdout. Binary và dự đoán được khóa trước khi ghép nhãn. Có 1.399/1.408 ca khớp oracle, chín ca khác đều giữ lại, gồm một dương và tám âm. Phủ quyết định trên mọi ca là 70,74%. Recall theo lịch main đạt 471/730 = 64,52%, còn 259 dương giữ lại. Kết quả này dành cho trường main_decision khi bật --step-model --json. [Giao thức và giới hạn](independent-evaluation.md).

Nếu áp kết luận handler mặc định vào câu hỏi main, có 106 dương đúng, 45 âm đúng, 15 dương trên bằng chứng loại trừ và bốn dương trên bằng chứng bắt buộc giữ lại. Trong 125 dương mặc định, 16 ca không có bất kỳ lần vào thành phần bị ảnh hưởng nào theo lịch ẩn. Mô hình step áp sang chuẩn v2 cũng tạo 27 dương và 53 âm trên các ca phải giữ lại. Vì vậy G03 và G08 chỉ đạt một phần khi xét toàn bộ sản phẩm. Nhãn cuối đã mở chỉ phục vụ tái lập và phân tích sai số.

**13.** Collector đọc lại 48 run, 56 attempt, 320 job bằng 298 yêu cầu API. Digest và vị trí job khớp bản lưu. Mẫu số chính giữ 52 marker A. Bổ sung workflow lịch sử khôi phục bốn reusable, đồng thời loại bốn bản ghi cũ ở retry. Chưa có dispatch mới. Đề nghị duyệt 56 lượt vẫn chờ. [Biên nhận](../../../benchmarks/phase3/v3/hosted/receipts.json).

**14–15.** Thông lượng B5 giảm từ 9,57 xuống 7,20 ca/s. Đỉnh working set giảm từ 17.477.632 xuống 16.486.400 byte. 100.000 job xử lý theo lô tăng dung lượng khoảng 11,23%, thời gian verify từ 26,62 lên 30,46 giây. Windows/Linux amd64 đã qua test, race, vet, lint, govulncheck, fuzz, cài sạch và demo ngoại tuyến. Cả hai mục tiêu coverage còn thiếu. [Đo trước/sau](before-after.md), [lệnh và đầu ra](../../../benchmarks/phase3/v3/checks/quality.json).

**16.** So sánh đối thủ cũ vẫn có giá trị trong phạm vi phiên bản và dữ liệu đã lưu. Chưa chạy đối thủ trên bộ mới nên chưa có thứ hạng mới. [Nghiên cứu](../competitor-e2e.md).

**17–18.** Còn lỗi suy luận mặc định, workflow lồng chưa đủ chứng cứ, bốn composite chưa truy vết nội bộ và 76 post chưa chứng minh entry. Giữ bản dev. G16 chờ quyền chạy thêm. [Giới hạn](remaining-limitations.md), [16 cổng](final-gates.md), [review](independent-review.md).

**19–20.** Từ thư mục gốc, Python 3.12 bật assertions và CLI đã đóng gói chạy các lệnh dưới. Lệnh require-rc trả mã 1 theo kết quả nghiệm thu hiện tại. Gói source có thể bỏ đối số binary ở lệnh check.

```powershell
python benchmarks/phase3/preserve.py
python benchmarks/phase3/check.py dist/v0.1.0-dev.3/runwitness-windows-amd64.exe
python benchmarks/phase3/gates.py
python benchmarks/phase3/gates.py --require-rc
```

[Khóa binary và nguồn](../../../benchmarks/phase3/v3/freeze.json) chứa SHA-256 để đối chiếu. [Hướng dẫn](../../../benchmarks/phase3/README.md) dẫn tới các bản ghi tái lập.

