# Recovery and performance interpretation

The [scaling study](../performance.md) covers bounded shards. The [collector integration test](../../internal/collector/collector_test.go) intentionally exercises a different workload with network scheduling against a loopback server.

The measured first request population is one repository identity read, one throttle response, one inventory retry, four historical definition fetches, eight attempt metadata calls, eight job inventories, eight direct log downloads and eight archive checks. The 39 calls include the recovered error. Resume repeats the first two logical inventory operations. Local checkpoint parsing can cost more time than the loopback transport. The retained [run transcript](../development/checks/collector.txt) includes both elapsed times.

A checkpoint is useful after an interrupted context. Use the identical collection scope and an unpublished output path. An already published directory is immutable. Preserve partial cases, reduce the time range if needed and start a separate case to obtain fresher information. The current implementation materializes projections for the entire bounded case. Each job log is scanned line by line after the bounded HTTP body is read. There is no general streaming search index over all collected jobs.
