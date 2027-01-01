# Local scaling measurements

The [Windows transcript](../benchmarks/perf/windows.txt) records a serial measurement with Go 1.27.5 on an i7-12650H, GOMAXPROCS 16 and approximately 16 GiB of RAM. The fixture uses a short log and two timed steps. For each size the test creates **independent shards of up to 1,000 jobs**. Each stage measures the total elapsed wall time on the local machine, excluding any GitHub API wait. Save includes a second analysis and three report formats. Verification includes full rendering and byte replay. The allocation delta is cumulative. Heap sampling occurs after verification of each shard, so it can miss transient peaks.

| Jobs | Parse ms | Analyze ms | Publish ms | Verify ms | Aggregate bytes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 4.543 | 0.534 | 28.674 | 95.976 | 717,601 |
| 1,000 | 47.105 | 11.945 | 164.126 | 299.530 | 7,106,760 |
| 10,000 | 683.722 | 119.867 | 2,901.216 | 3,982.195 | 71,928,960 |
| 100,000 | 4,782.453 | 961.986 | 16,444.104 | 27,583.676 | 724,385,154 |

At the largest scale the parser averaged 20,910 jobs/s and the maximum post-shard heap sample was 39,096,704 bytes. An isolated parser microbenchmark measured 44,320 ns/op, 5,107 B/op and 12 allocations per job. Every shard must independently validate. A single large investigation exceeding the per-file size or work bound must be subdivided. These measurements support sharding and identify replay and rendering as the main time costs. Further work should profile the duplicate JSON walk and HTML generation before changing them.

Run in PowerShell from the repository root.

```powershell
$env:RW_SCALE = '1'
go test -v ./benchmarks/perf -bench . -benchmem -count=1
Remove-Item Env:RW_SCALE
go test -count=1 -v ./internal/collector -run TestInventoryThroughBundle
```

The [local REST fixture](development/checks/collector.txt) uses three workers and four runs. A bounded retry contributes to the first pass. Resume refreshes repository identity and inventory, cutting 39 HTTP requests to two. File system latency can dominate this tiny local exercise. Counts cover client attempts including retries and exclude transport redirects. Service wait, real retention limits and live API costs are unmeasured. The [execution ledger](../benchmarks/release/summary.md) gives per-process time and peak working set across more varied fixtures.
