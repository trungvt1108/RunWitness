# RunWitness — báo cáo sản phẩm và chuẩn bị phát hành

> Đây là hồ sơ nghiệm thu cục bộ trước publication; các câu về chưa push/release mô tả thời điểm đó. Xem [public release report](PUBLIC-RELEASE-REPORT.vi.md) cho trạng thái công bố mới và [publication audit](release/publication-audit.md) cho các bản sao metadata đã lọc. Số liệu, gate và nguồn bằng chứng bên dưới được giữ nguyên.

Ngày kiểm chứng:2027-01-01. Quyết định: **chuẩn bị cục bộ v0.1.0-beta.1 cho investigation triage**. Không phát hành stable0.1.0, không push mã nguồn chính, không tạo GitHub Release hoặc thay đổi visibility. Không dispatch thêm workflow. Các gate triage đã đo đạt mục tiêu trong quần thể đăng ký; authenticated execution vẫn **NOT DEMONSTRATED**.

## 1. Phạm vi sản phẩm cuối cùng

RunWitness là CLI Go phục vụ GitHub Actions supply-chain incident triage, historical evidence reconstruction và offline evidence verification. Phạm vi gồm historical SHA, partial rerun, source-reported exposure, ưu tiên lead, missing evidence, scoped exclusion, attribution giữa attempt và bàn giao có thể tái lập. [Product scope](product-scope.md) và [release contract](research/release-contract.md) là hợp đồng hiện tại.

Không có AI API, SaaS server, dashboard hoặc dịch vụ trả phí. Công cụ không chạy mã từ repository được điều tra. Credential chỉ cần khi collect/scan GitHub; các bước còn lại chạy ngoại tuyến.

## 2. Vấn đề đã giải quyết

Danh sách lead đưa các quan sát có giá trị ra khỏi trạng thái chỉ nhìn thấy0 authenticated findings: HIGH_PRIORITY_REVIEW, POTENTIAL_EXPOSURE, CONFIGURATION_REFERENCE và INSUFFICIENT_EVIDENCE. Mỗi lead giữ repository/workflow/run/attempt/job, step hoặc stage unknown, action, SHA, IOC, nguồn/trust, evidence/counterevidence, uncertainty, gaps và next action.

Có triage và explain lead; terminal/JSON/Markdown/HTML dùng cùng report. Counter có định nghĩa và mẫu số riêng, deduplicate theo phạm vi sự kiện thích hợp. Verifier kiểm tra liên kết và tái sinh cả report lẫn renderings. Shared-clock không đủ để gán một lead vào step duy nhất. Xem [implementation](../internal/analysis/leads.go), [rendering](../internal/reporting/report.go) và [verifier](../internal/bundle/bundle.go).

## 3. Lý do điều chỉnh phạm vi nghiên cứu

Plaintext log và service step result có thể cùng mô tả một nguồn không xác thực. Hash bảo toàn bytes không chứng minh log writer hoặc việc mã đã vào handler. Vì vậy giá trị điều tra được đánh giá bằng oracle lead riêng, không đổi tên lead recall thành execution recall.

Giữ nguyên toàn bộ acceptance report và dataset Phase1–4. [Disposition](research/original-gates-disposition.md) công bố các gate cũ chưa đạt. [Control](../benchmarks/product/control.json) khóa7005 file benchmark lịch sử theo SHA-256; preserve/check xác nhận không đổi bytes. README và tài liệu sản phẩm cũ được lưu thành bản archival trong research.

## 4. Từ Phase1–4 đến sản phẩm cuối

| Mốc | Kết quả giữ lại và trạng thái |
|---|---|
| Phase1 | Thí nghiệm1000 ca; scorer lịch sử ghi311 unexpected CLI outcomes. [Hồ sơ gốc](../benchmarks/results/summary.md) không sửa. |
| Phase2 |375 positive observations theo oracle nguồn và24 cleanup-main;56 hosted attempts. Các kết luận thiếu căn cứ được đánh giá lại ở các phase sau, không ghi đè score cũ. |
| Phase3 | Phát hiện16 default false positives và80 cross-model unsupported conclusions; các lỗi này chặn hợp đồng nghiên cứu lúc đó. |
| Phase4 |16/16 và80/80 đã rút lại;96/96 không tái diễn.311 lỗi unfinished_job không tái diễn, chỉ47/311 còn complete theo trust policy mạnh hơn. |
| Holdout Phase4 |45 scoped negatives,435 abstentions,0 authenticated positives; decision coverage45/480. Old authenticated positive recall0/530. |
| Coverage Phase4 |79,6% overall và88,7% analysis; trạng thái lịch sử không đổi. |
| Beta triage |324/324 broad candidates đúng và tìm đủ trên384 ca;0 unsupported forensic assertions. Coverage88,6% overall và97,3% analysis. |

Nguồn: [Phase4 report](research/phase4/final-report.vi.md), [original gates](research/original-gates-disposition.md), [product metrics](../benchmarks/product/metrics.json). Bộ scorer execution cũ vẫn tạo507 khác biệt với policy hiện tại; đây không phải507 lead errors. Không bỏ các trường hợp này khỏi hồ sơ.

## 5. Lead precision, recall và attribution

| Chỉ tiêu | Kết quả/mẫu số |
|---|---|
| Broad lead precision |324/324 =100% |
| Broad lead recall |324/324 =100% |
| Run-attempt attribution |324/324 =100% |
| Historical SHA identity khi xác định được |288/288 =100% |
| Evidence/finding/counter/gap references |2918/2918 hợp lệ |
| Detectable missing attempts |12/12 |
| Missing attempt/job/log obligations |36/36 |
| Diagnostic obligations |60/60 |
| Unsupported forensic positives / exclusions |0/384 và0/60 exclusions |
| False reassurance trên ca oracle-open |0/324 |
| Critical broad cross-attempt errors |0/324 |
| Duplicate logical lead records |0/396 |

Broad discovery gồm HIGH/POTENTIAL/CONFIG, deduplicate theo repo/run/attempt/job/action. Queue vật lý có276 actionable records,60 configuration records và60 diagnostics; các stage khác nhau có thể thuộc một broad candidate. Eligible populations được đăng ký trước khi mở final labels, không thay mẫu số để đạt điểm. [Score](../benchmarks/product/final/score.json), [protocol](../benchmarks/product/independent/protocol.md) và [join script](../benchmarks/product/metrics.py) cho phép kiểm tra lại.

## 6. Giới hạn authenticated execution

Authenticated precision/recall hiện **NOT DEMONSTRATED**. Old recall0/530 không chuyển thành PASS. imported plaintext có thể tạo lead hợp lệ kể cả simulator biết log là giả; lead yêu cầu điều tra, không xác thực entry. Secret access, payload success và exfiltration vẫn chưa được chứng minh.

Secondary source-stage precision240/240; recall240/252 =95,24%.12 ca missing setup giữ configuration lead nhưng từ chối stage attribution. Đây là hạn chế công bố riêng; không phải recall primary324/324. Không có mục tiêu mandatory99% stage recall trong protocol này.

## 7. Independent evaluation cuối

Agent đánh giá độc lập viết generator/oracle/protocol/scorer32 families,96 validation và384 final cases mà không import detector. Sau khi agent hết hạn mức thực thi, root vận hành phần còn lại. Do đó organizational independence là **PARTIAL**, không phải external independent audit hay custody tách biệt bằng máy/tài khoản riêng.

Validation round1 lỗi2 fixture trùng ordinal, giữ nguyên batch invalid. Root sửa generator trước khi mở final labels và sửa lead shared-clock theo validation. Round2 đạt96/96 import và81/81 broad candidates. Final pin binary/source/dataset, đóng384 predictions với0 lỗi trước khi mở nhãn; không sửa production sau unblinding. [Báo cáo đầy đủ](research/final-independent-evaluation.md) nêu seal, closure, dữ liệu lỗi, quần thể reject và giới hạn đánh giá.

## 8. Replay112 hosted attempts

Không có dispatch mới. Replay96 runs,112 attempts và560 listed jobs từ hai nguồn lịch sử đã khóa: Phase2 và Phase4, mỗi nguồn48 runs/56 attempts. Reports beta được tạo ở thư mục mới; source và forensic findings bằng bản đã lưu trong Phase4, xác nhận bằng so sánh trực tiếp.

| Nguồn replay | Jobs | Leads | Phân loại |
|---|---|---|---|
|56 attempts cũ |320 |323 |44 potential,232 configuration,47 insufficient |
|56 attempts Phase4 |240 |210 |83 potential,53 configuration,74 insufficient |

Không có HIGH khi shared timestamps không hỗ trợ lead step duy nhất. Không có authenticated entry; cả hai investigation vẫn ABSTAIN. Carried jobs không tạo lead mới cho attempt sau. Số lead không phải số lần thực thi: có thể bao gồm revision/stage/diagnostic khác nhau. [Metrics](../benchmarks/product/metrics.json), [old bundle](../benchmarks/product/hosted-old/manifest.json), [new bundle](../benchmarks/product/hosted-new/manifest.json), [observer verification](../benchmarks/phase4/live/verify.py) là bằng chứng.

## 9. Baseline comparison

Đã chạy CLI thật của github/audit-actions-workflow-runs, step-security/trivy-compromise-scanner và JulietSecurity/abom tại commit pin. B3/B4 dùng12 loopback run archives và pagination101 runs; ABOM đọc workflow3 uses ngoại tuyến. RunWitness dùng cùng literal log với metadata projection được công bố riêng;112 attempts không phải benchmark thu thập trực tiếp đối đầu với các tool khác.

Đóng góp đo được là tích hợp historical attribution, source-relative lead queue, missing evidence và offline verification. Không tuyên bố world-first, runtime authentication hoặc thắng toàn diện. [Comparison](research/final-competitor-comparison.md) chứa task matrix, raw traces, licenses, pin, cài đặt, playbook và giới hạn.

## 10. Test coverage

Final profile dùng go test ./... -coverpkg=./..., giữ cả collector, CLI, release/replay scripts và lab trong denominator. Deduplicate block locations trước khi tổng hợp:

| Phạm vi | Covered/total statements | Tỷ lệ |
|---|---|---|
| Overall |2836/3201 |88,60% |
| Core analysis |1160/1192 |97,32% |

Core unit-only run cũng đạt95,3%; không dựa riêng vào việc tích hợp gọi gián tiếp. Tests mới tập trung malformed service ledger, cancellation, source scope, historical lineage, unsafe input, archive CRC, collector interruption, retries và release artifacts. [Raw coverage](../benchmarks/product/quality-windows-final/coverage.out), [quality logs](../benchmarks/product/quality-windows-final/checks.json), [metrics](../benchmarks/product/metrics.json).

## 11. Security review

go test, race, vet, golangci-lint, govulncheck và bốn fuzz targets đều PASS; fuzz5 giây/target,2 workers, không phải chứng minh toàn bộ input space. govulncheck ghi nhận không có known vulnerabilities ở lượt chạy. Các boundary gồm log giả, malformed/oversized JSON/YAML, ZIP traversal/symlink/CRC, terminal/HTML injection, redirect credentials và forged bundle.

Đã tăng kiểm tra file identity qua opened handle và size/mtime sau read; không tuyên bố atomic snapshot trước privileged local writer. Không tự chạy Action của mục tiêu, không gửi evidence tới AI hoặc scanner bên thứ ba. [Production review](research/final-security-review.md) và [SECURITY](../SECURITY.md) ghi các residual risks.

## 12. Performance

Final384 import dưới4 workers: median56,50ms, p95 khoảng73,07ms, bao gồm process startup, parse/analysis/report, không gồm GitHub network.12 literal projected imports tổng387,01ms, peak11,48MiB/process;101 imports tổng3273,86ms, peak11,29MiB/process.

B3 median2827,05ms/12 loopback runs, peak62,34MiB; B4 median48,06ms, peak15,05MiB. ABOM median25,41ms cho một workflow3 uses, peak9,37MiB. Khác task nên không xếp hạng tốc độ chung. [Raw measurements](../benchmarks/product/tool-measurements.json) và [comparison](research/final-competitor-comparison.md).

## 13. Release readiness

Các mandatory triage targets đã có bằng chứng đạt trong quần thể đã đăng ký. Chọn **beta.1**, với bounded synthetic evaluation và partial organizational independence được công bố; không tự nâng thành stable. Windows/Linux amd64 install/runtime PASS. Năm target build và SBOM/checksum đã kiểm tra. CI dùng contents:read, immutable dependency pins và không persist checkout credentials; actionlint chạy cục bộ. Hosted CI mới chưa chạy.

Source package, binaries, SBOM, SHA256SUMS, evidence và full handoff được chuẩn bị cục bộ theo [release preparation](../RELEASE.md). Không có source push, GitHub Release, đổi visibility, chi phí hoặc workflow dispatch mới.

## 14. Những chức năng chưa được xác minh

Native Linux arm64/macOS amd64/macOS arm64 chưa chạy, chỉ cross-compile. Không có authenticated historical entry channel; không chứng minh runner chưa bị chiếm, toàn bộ nested dependency, retention của deleted runs hoặc impact. Không có human analyst usability trial, external audit, public CI run mới, chữ ký phát hành hoặc build provenance attestation. Mất setup có thể làm mất stage attribution dù candidate còn tồn tại.

## 15. Hướng dẫn Windows và Linux

[Installation](installation.md), [README](../README.md) và [CLI reference](cli-reference.md) mô tả build, checksum, doctor, demo, triage, explain, coverage, gaps, export và verify. [Windows clean-install record](../benchmarks/product/install-windows.json) thực thi các command local; [Linux script](../benchmarks/product/linux.sh) chạy test/race/vet, go install, so binary, checksum và workflow offline trong container sạch trên Linux amd64.

Ví dụ OWNER/REPO/LEAD_ID/DIGEST là placeholder. Collection example được kiểm tra syntax/offline rejection và collector integration với nguồn giả; không giả vờ đã dùng credential thật để điều tra repository mới. Bằng chứng hosted chỉ là lab đã được ủy quyền trước đây.

## 16. Command tái lập

Từ root checkout với Python và toolchain phù hợp:

```powershell
python benchmarks/product/check.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe
python benchmarks/product/preserve.py
python benchmarks/product/verify-original.py
python benchmarks/phase4/live/verify.py
go test ./...
go test -race ./...
go vet ./...
go run ./scripts/checkdocs
```

[Reproduction guide](../benchmarks/product/README.md) có command tạo fresh final replay,1728/1408 retired replays,96 crosswalk,1000 deterministic/integrity cases và112 hosted attempts. Chạy lại trên cùng final đã mở nhãn chỉ chứng minh repeatability, không là holdout độc lập mới.1000/1000 verify và identical;100/100 mutation detection.311 cancellation structural defects không tái diễn nhưng264/311 vẫn PARTIAL theo trust policy mạnh hơn.

## 17. Artifact và checksum

Executable Windows được đánh giá có SHA-256 `35cf746f0c7c3bfadbba5eee3d8b0381a2859d17086537e53f0e95c0272782c6`. [Candidate](../benchmarks/product/candidate.json) khóa production sources; hai hosted manifest mới là `4aca694c2bf95efcc42c0b1d35aecd762eb19e525850d50535f3c1cd815f0870` và `7f4855eb822d1897b55fedf410d7f8ca9657bed1078d6d527c32ff21174be0a4`.

Thư mục dist/v0.1.0-beta.1 chứa5 binaries, CycloneDX1.5 SBOM và SHA256SUMS. dist/product-handoff chứa source/tools/evidence/full ZIP, historical controls, SHA256SUMS và VERIFY.json của kiểm tra giải nén sạch. Checksum ZIP nằm ngoài ZIP để tránh self-reference; phải đối chiếu qua kênh tin cậy khi bàn giao. Bộ đóng gói loại credential, cache, environment files, upstream checkouts và raw external log caches. [Packaging procedure](../benchmarks/product/package.py) tạo và kiểm tra archive, không publish.

GIF demo thật30 giây, không âm thanh, không token/Internet: [GIF](media/product.gif), [cast](media/product.cast), [recording metadata](media/product-recording.json). Các JSON field rút gọn để đọc được được ghi rõ là projections, không tạo output giả.

## 18. Mô tả ngắn cho GitHub

RunWitness: a local Go CLI for GitHub Actions supply-chain incident triage, historical attempt reconstruction, evidence-backed investigation leads, and offline evidence integrity verification. Source-reported observations remain distinct from authenticated execution.

## 19. CV bullet points có căn cứ

- Xây dựng CLI Go điều tra GitHub Actions với historical SHA/partial rerun attribution, evidence-linked lead queue và deterministic offline verification.
- Kiểm chứng324/324 lead precision/recall trong384 synthetic cases đã đăng ký; replay112 hosted attempts; giữ rõ giới hạn xác thực runtime và partial evaluation independence.
- Bổ sung tests và hardening đạt88,6% overall/97,3% analysis coverage; native Windows/Linux, race/lint/vulnerability/fuzz checks,100/100 tamper detection.

Không ghi “proved all historical execution”, “world-first” hoặc real-world precision100%.

## 20. Future research

Ưu tiên runtime observer độc lập, origin authentication, invocation/job/attempt binding, lifecycle, replay protection, key custody, retention và privacy theo [feasibility study](research/authenticated-runtime-evidence.md). Không dùng Action tự báo cáo để xác thực chính nó. Telemetry mới chỉ hỗ trợ các lần chạy đã được quan sát hoặc có lịch sử phù hợp; không khôi phục quá khứ không có chứng cứ.

Các bước tiếp theo có phạm vi hữu hạn: native ARM/macOS test, external custody/evaluation, analyst usability study và đo collector trên nguồn được ủy quyền. Mọi dispatch, public source push hoặc GitHub Release mới cần ủy quyền tương ứng; bản triage hiện tại không phụ thuộc vào việc mở thêm phase.
