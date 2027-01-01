# RunWitness — báo cáo phát hành public beta

Đã phát hành **v0.1.0-beta.1** dưới dạng **prerelease**. Không phát hành stablev0.1.0; không force push, đổi lịch sử tag, tác động repository khác hoặc dispatch thêm research lab.

## Repository, release và identity

- Repository:[trungvt1108/RunWitness](https://github.com/trungvt1108/RunWitness), PUBLIC, ownertrungvt1108.
- Release:[RunWitness v0.1.0-beta.1 — Public Beta](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1), published, prerelease=true.
- Tag:`v0.1.0-beta.1`, annotated, trỏ đến release commit`a8b211186393daed71f2086b09de2adca30f0922`.
- Git author:`trungvt1108 <thanhtrungsn2021@gmail.com>`; API GitHub trên commit xác nhận author.login=trungvt1108. Email trùng authenticated profile và các public commit đã liên kết. Không truy cập được verified-email settings với OAuth scope hiện tại; không tuyên bố đã kiểm tra settings đó.
- Commit/tag/executables không được ký. Không tạo attestation hoặc provenance giả. Source commit, benchmark binary và release assets là các identity riêng.

Báo cáo này là bản ghi sau publication trên default branch. Tag source đóng băng trước bước tải lại public assets, nên không sửa tag để chèn bằng chứng tương lai. Mã production không đổi giữa release tag và commit bổ sung tài liệu; kiểm tra candidate source pins vẫn được giữ.

## Hosted CI trên release commit

[Run53144151771](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771) thực sự completed/success, eventpush, attempt1, head`a8b211186393daed71f2086b09de2adca30f0922`. Cả5 job PASS trước khi tạo tag và prerelease:

| Target | Kết quả | Job | Native binary SHA-256 |
|---|---|---|---|
|Native darwin-arm64|PASS|[164568417346](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771/job/164568417346)|`aabe6514f27b9bcb232fdf62f02ae567d5949904ca197cd77e747bc4f08d0a7a`|
|Native linux-arm64|PASS|[164568417495](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771/job/164568417495)|`0c39d883b63f1fc6f44904d8c5f5cb3006e5b5d8a21ede8995b859a1f1ce1d48`|
|Native windows-amd64|PASS|[164568417532](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771/job/164568417532)|`35cf746f0c7c3bfadbba5eee3d8b0381a2859d17086537e53f0e95c0272782c6`|
|Native darwin-amd64|PASS|[164568417571](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771/job/164568417571)|`89eb8c3d96b49377e327b44508b48ee1f03c1ed7f24d031830bf0c2ea4401654`|
|Native linux-amd64|PASS|[164568417574](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771/job/164568417574)|`b07dad5038d52085a203815f93909117487a8a7d139d99774f7ed6cbf8ce02e9`|

Mỗi target chạy build, unit/integration tests, vet, documentation links và native CLI doctor/demo/triage/explain/report/coverage/gaps/external-digest verification. Linux/macOS chạy race detector. Linux amd64 còn chạy publication audit, các bộ kiểm tra consistency/ledger, lint và govulncheck. Các bước không áp dụng cho platform được skip rõ trong [CI receipt](release/hosted-ci.json), không tính thành test đã chạy.

Runner labels là Windows2025, Ubuntu24.04 x64/ARM64 và macOS15 Intel/ARM64 tiêu chuẩn cho public repository. contents:read, Action pins đã đối chiếu upstream, persist-credentials:false, cache:false và không upload Actions artifacts. Không dùng larger runner hoặc dịch vụ trả phí. [Cơ chế public runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) và [billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) là cơ sở lựa chọn cấu hình; không tuyên bố đã truy cập hóa đơn tài khoản.

## Published assets và SHA-256

Đã tải lại đủ11 asset qua public HTTPS **không dùng Authorization hoặc GitHub token**, so sánh với artifact nguồn đã kiểm chứng, rồi kiểm tra từng dòng SHA256SUMS:

| Asset | Bytes | SHA-256 | Public download/checksum |
|---|---:|---|---|
|[LICENSE](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/LICENSE)|1080|`9a3ea897d620cbc31981879966be0796e19aa6265174bbe6f125abde5dca8c3b`|PASS|
|[RELEASE-IDENTITY.json](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/RELEASE-IDENTITY.json)|1921|`aadaad7b2f8de6ced3ef8fc3038daae0869d879889023d78e55dd30bac8f9c3a`|PASS|
|[RunWitness-0.1.0-beta.1-research.zip](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/RunWitness-0.1.0-beta.1-research.zip)|48622160|`ff56a6167f32510a40ab79f5f110ea7c08420bd297a9c09dc513afe0ebe40e08`|PASS|
|[runwitness-darwin-amd64](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-darwin-amd64)|15319776|`89eb8c3d96b49377e327b44508b48ee1f03c1ed7f24d031830bf0c2ea4401654`|PASS|
|[runwitness-darwin-arm64](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-darwin-arm64)|14267778|`aabe6514f27b9bcb232fdf62f02ae567d5949904ca197cd77e747bc4f08d0a7a`|PASS|
|[runwitness-linux-amd64](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-linux-amd64)|14986605|`b07dad5038d52085a203815f93909117487a8a7d139d99774f7ed6cbf8ce02e9`|PASS|
|[runwitness-linux-arm64](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-linux-arm64)|13890016|`0c39d883b63f1fc6f44904d8c5f5cb3006e5b5d8a21ede8995b859a1f1ce1d48`|PASS|
|[runwitness-windows-amd64.exe](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-windows-amd64.exe)|15211520|`35cf746f0c7c3bfadbba5eee3d8b0381a2859d17086537e53f0e95c0272782c6`|PASS|
|[sbom.cdx.json](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/sbom.cdx.json)|430|`72d60dda3ec69a94f0ee067afd2793e99e9f20153663dd14b1342a9ed604516c`|PASS|
|[SHA256SUMS](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/SHA256SUMS)|888|`ace9a2e67bf392faa815a8a3f9cf53b40ade91c10b62fb08c66dea1c922bf264`|PASS|
|[THIRD-PARTY-NOTICES.txt](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/THIRD-PARTY-NOTICES.txt)|15103|`adeb6cb73d144962ebe7a6e8988bd1146d661e0f46093cc11d06c73e515b9686`|PASS|
|[PUBLIC-VERIFICATION.json](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/PUBLIC-VERIFICATION.json)|9171|`48e690f268dc25195b3bdbcd48434895d3111eb150afacef4c608e9f6b2a6ce7`|Post-publication verification receipt|

SHA256SUMS chứa các file dữ liệu ban đầu, không tự băm chính nó. Bảng trên và [public verification receipt](release/public-verification.json) ghi cả digest của checksum file. PUBLIC-VERIFICATION.json được thêm sau khi tải lại11 asset ban đầu; digest của receipt nằm trong bảng thay vì tự tham chiếu bên trong nó. [RELEASE-IDENTITY.json](https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/RELEASE-IDENTITY.json) khóa source commit và asset identities. Các release binaries tái sử dụng đúng acceptance artifacts Go1.27.5, CGO0, trimpath/buildvcs=false; cả5 bản native CI dựng lại cho digest giống hệt. Không suy diễn equality khi chưa so sánh.

THIRD-PARTY-NOTICES.txt bao gồm license của Go runtime/stdlib, YAML Apache2.0 và các phần libyaml MIT. SBOM CycloneDX1.5 liệt kê runtime/module, không phải chứng nhận provenance hoặc inventory OS đầy đủ. Source code do dự án phát hành theo MIT.

## Cài đặt sạch, demo và integrity

Windows amd64: copy executable đã tải lại vào thư mục tạm mới, không có GH_TOKEN/GITHUB_TOKEN; version, doctor, demo, triage, explain, coverage, gaps và verify với external digest đều PASS. Demo có4 leads và affected=false. Sai trusted digest bị từ chối với exit4.

Linux amd64: chạy chính binary vừa tải qua public Release trong container Linux amd64 sạch với **network:none**; doctor, demo, triage và external manifest verification PASS. Không build thay binary tải xuống. macOS/ARM64 được kiểm thử native trong5 hosted jobs; digest equality nối các bản native đã chạy với bytes được phát hành. Không tuyên bố đã trực tiếp cài đặt qua desktop/macOS Gatekeeper trên mọi OS version.

Repository page, release page, raw README và raw GIF đều trảHTTP200 qua public unauthenticated requests. GIF tải lại khớp digest của recording30 giây gốc. Research ZIP quaCRC và Git archive comment khớp release commit. [Receipt](release/public-verification.json) ghi command/exit và stdout/stderr hashes, không publish private temporary paths hoặc signed storage redirects.

## Public source audit và khả năng tái lập

[Publication audit](release/publication-audit.md) mô tả quét toàn bộ source và container gzip/ZIP lồng nhau, token/PAT/API-key/private-key patterns, signed URL, đường dẫn cá nhân, file môi trường, caches, third-party checkouts và kích thước file. Signed URL chỉ xuất hiện ở fixture example.org cố ý vô hiệu; không phải URL tải evidence thật.

Giữ nguyên workspace/handoff gốc. Public tree riêng có các metadata host-path derivatives và link migration với [original/public digests](release/publication-transformations.json). Labels, oracle, schedules, metric values, prediction streams, normalized evidence và production source pins không đổi. Hai archive metadata derivatives vẫn phân biệt với các archive gốc; không gọi chúng byte-identical. Các strict original-byte audits có thể cần cây nghiệm thu gốc, trong khi thuật toán benchmark và current replay dùng đầy đủ đầu vào đã công khai.

Đã clone repository public vào thư mục mới và thực sự chạy publication audit, product consistency checker và checkdocs thành công. Research ZIP chứa benchmark/schema/research reports từ chính release Git tree. Dữ liệu private, raw download caches, build caches, compiler/upstream checkouts và original full handoff ZIPs không upload. Không chạy mã repository đang điều tra.

## Benchmark claims và giới hạn

324/324 broad synthetic lead precision/recall trên384 final cases;288/288 resolvable historical SHA identities;324/324 run-attempt attribution;112 hosted attempts replayed;1000/1000 deterministic replays;100/100 trusted-reference mutations detected; coverage88.6% overall và97.3% analysis. [Raw score](../benchmarks/product/final/score.json), [metrics](../benchmarks/product/metrics.json) và [independence account](research/final-independent-evaluation.md) giữ nguyên mẫu số.

**Authenticated execution vẫn NOT DEMONSTRATED.** Lead accuracy không chứng minh actual historical code execution; source-stage recall240/252; organizational independence PARTIAL. Các gate authenticated cũ không chuyển thành PASS. Mất log/history, hostile plaintext, shared timestamps và nested dependency vẫn có thể làm cuộc điều tra không đầy đủ; không chứng minh secret access, exfiltration, payload success hay runner không bị chiếm.

Nghiệm thu ban đầu chỉ native Windows/Linux amd64 và cross-compile các target còn lại. Publication bổ sung native Linux ARM64/macOS AMD64/ARM64 với URL/job/digest thực tế phía trên; kết quả cũ được giữ theo thời điểm của nó. Không có external audit hoặc human analyst usability study.

## Windows và Linux

Windows PowerShell:

```powershell
Invoke-WebRequest https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-windows-amd64.exe -OutFile runwitness.exe
Invoke-WebRequest https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/SHA256SUMS -OutFile SHA256SUMS
Get-FileHash ./runwitness.exe -Algorithm SHA256
.\runwitness.exe doctor --offline
.\runwitness.exe demo --offline --output demo-case
$digest = (Get-FileHash demo-case/manifest.json -Algorithm SHA256).Hash.ToLower()
.\runwitness.exe verify demo-case --strict --digest $digest
```

Đối chiếu binary hash với dòng runwitness-windows-amd64.exe trong SHA256SUMS qua nguồn tin cậy. Chọn output directory mới.

Linux amd64:

```sh
curl -fLO https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-linux-amd64
curl -fLO https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x runwitness-linux-amd64
./runwitness-linux-amd64 demo --offline --output demo-case
digest=$(sha256sum demo-case/manifest.json | cut -d ' ' -f1)
./runwitness-linux-amd64 verify demo-case --strict --digest "$digest"
```

Để tái lập từ source: clone, checkout tag, go test ./..., go run ./scripts/checkdocs, python benchmarks/product/check.py và đọc [reproduction guide](../benchmarks/product/README.md). Checksum/integrity không xác thực nội dung của log gốc. Báo cáo sự cố riêng tư theo [SECURITY](../SECURITY.md).

## English CV description

Released an evidence-aware Go CLI for GitHub Actions supply-chain incident triage, historical attempt reconstruction and offline evidence verification. Evaluated324/324 broad synthetic investigation leads across384 cases, replayed112 hosted attempts, and validated1000 deterministic replays plus100 trusted-reference integrity mutations. Published an unsigned prerelease with native five-target CI, public artifact checksum verification and clean Windows/Linux installation tests, while explicitly distinguishing source reports from authenticated execution.
