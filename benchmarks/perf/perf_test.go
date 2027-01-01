// Package perf measures serial offline processing with bounded, independent shards.
package perf

import (
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"time"
)

const epoch = "2025-01-01T00:00:00Z"

var lines = "2025-01-01T00:00:01Z Download action repository 'lab/probe@v1' (SHA:" + strings.Repeat("1", 40) + ")\n2025-01-01T00:00:05Z ##[group]Run lab/probe@v1\n"

func job(id int) model.Job {
	j := model.Job{ID: int64(id), Name: "build", Status: "ok", Conclusion: "success", Log: lines, Steps: []model.Step{
		{Number: 1, Name: "Set up job", Start: epoch, End: "2025-01-01T00:00:03Z", Conclusion: "success"},
		{Number: 2, Name: "Run lab/probe@v1", Start: "2025-01-01T00:00:04Z", End: "2025-01-01T00:00:07Z", Conclusion: "success"}}}
	parser.NormalizeJob(&j)
	return j
}
func BenchmarkParse(b *testing.B) {
	b.ReportAllocs()
	b.SetBytes(int64(len(lines)))
	for b.Loop() {
		if len(job(1).Events) != 2 {
			b.Fatal("projection")
		}
	}
}
func TestScale(t *testing.T) {
	if os.Getenv("RW_SCALE") != "1" {
		t.Skip("opt in via RW_SCALE=1")
	}
	p, e := incidents.Load("synthetic")
	if e != nil {
		t.Fatal(e)
	}
	t.Logf("runtime=%s %s/%s GOMAXPROCS=%d", runtime.Version(), runtime.GOOS, runtime.GOARCH, runtime.GOMAXPROCS(0))
	for _, count := range []int{100, 1000, 10000, 100000} {
		runtime.GC()
		var start, mem runtime.MemStats
		runtime.ReadMemStats(&start)
		var parse, decision, save, verify time.Duration
		var storage, peak uint64
		root := t.TempDir()
		for off := 0; off < count; off += 1000 {
			n := min(1000, count-off)
			begin := time.Now()
			a := model.Attempt{Number: 1, Expected: n, Jobs: make([]model.Job, n)}
			for i := range a.Jobs {
				a.Jobs[i] = job(i + off + 1)
			}
			r := model.Run{ID: int64(off + 1), Created: epoch, Workflow: ".github/workflows/lab.yml", Config: parser.Workflow("jobs:\n  build:\n    steps:\n      - uses: lab/probe@v1"), Attempts: 1, History: []model.Attempt{a}}
			s := model.Source{Version: "1", Repo: "lab/sample", Origin: "synthetic", Collected: epoch, Expected: 1, Runs: []model.Run{r}}
			parse += time.Since(begin)
			begin = time.Now()
			if len(analysis.Analyze(s, p).Findings) != n {
				t.Fatal("count")
			}
			decision += time.Since(begin)
			dir := filepath.Join(root, fmt.Sprint(off))
			begin = time.Now()
			c, e := bundle.Save(dir, s, p)
			if e != nil {
				t.Fatal(e)
			}
			save += time.Since(begin)
			begin = time.Now()
			if _, e = bundle.Verify(dir, c.Digest, true); e != nil {
				t.Fatal(e)
			}
			verify += time.Since(begin)
			runtime.ReadMemStats(&mem)
			peak = max(peak, mem.HeapAlloc)
			files, e := os.ReadDir(dir)
			if e != nil {
				t.Fatal(e)
			}
			for _, f := range files {
				st, e := f.Info()
				if e != nil {
					t.Fatal(e)
				}
				storage += uint64(st.Size())
			}
			if e = os.RemoveAll(dir); e != nil {
				t.Fatal(e)
			}
		}
		t.Logf("jobs=%d parse_ms=%.3f jobs_s=%.0f analyze_ms=%.3f save_ms=%.3f verify_ms=%.3f alloc_bytes=%d max_sampled_heap=%d storage_bytes=%d", count, parse.Seconds()*1000, float64(count)/parse.Seconds(), decision.Seconds()*1000, save.Seconds()*1000, verify.Seconds()*1000, mem.TotalAlloc-start.TotalAlloc, peak, storage)
	}
}
