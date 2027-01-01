package collector

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"io"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

var testLog = "2025-01-01T00:00:01Z Download action repository 'lab/probe@v1' (SHA:" + strings.Repeat("1", 40) + ")\n2025-01-01T00:00:07Z ##[group]Run lab/probe@v1\n"

func zipData(t *testing.T, names ...string) []byte {
	t.Helper()
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	for _, n := range names {
		w, e := z.Create(n)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = w.Write([]byte(testLog)); e != nil {
			t.Fatal(e)
		}
	}
	if e := z.Close(); e != nil {
		t.Fatal(e)
	}
	return b.Bytes()
}
func TestArchives(t *testing.T) {
	for _, n := range []string{"../x.txt", "evil\\log.txt", "log.txt:stream", "/outside", "folder/sub.txt"} {
		if archiveOK(zipData(t, n), 1) {
			t.Fatal(n)
		}
	}
	good := zipData(t, "a.txt", "b.txt")
	if !archiveOK(good, 2) || archiveOK(good, 3) || archiveOK(good[:12], 1) || archiveOK(zipData(t, "a.txt", "a.txt"), 1) {
		t.Fatal("archive constraints")
	}
}
func TestRedirectBoundary(t *testing.T) {
	first, _ := http.NewRequest("GET", "https://api.github.com/x/logs", nil)
	for _, url := range []string{"https://artifact.blob.core.windows.net/x", "http://a.blob.core.windows.net/x", "https://other.example", "https://a.blob.core.windows.net:443/x", "https://a.blob.core.windows.net.other.example"} {
		r, _ := http.NewRequest("GET", url, nil)
		r.Header.Set("Authorization", "test")
		r.Header.Set("Referer", "test")
		e := allowRedirect(r, []*http.Request{first})
		if (e == nil) != (url == "https://artifact.blob.core.windows.net/x") || r.Header.Get("Authorization") != "" || r.Header.Get("Referer") != "" {
			t.Fatal("redirect policy")
		}
	}
}
func TestStatusLedger(t *testing.T) {
	for _, code := range []int{401, 403, 404, 410, 422, 429, 500, 502, 503, 307, 206, 200} {
		t.Run(fmt.Sprint(code), func(t *testing.T) {
			srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.Header().Set("Retry-After", "0"); w.WriteHeader(code) }))
			defer srv.Close()
			c := client{base: srv.URL, http: srv.Client()}
			if _, s := c.get(t.Context(), "/x", "run", 64); s == "ok" || len(c.issues) != c.requests || c.requests < 1 || c.requests > 3 || c.issues[0].Recovered {
				t.Fatalf("%s %+v", s, c.issues)
			}
		})
	}
	if backoff(http.Header{}, 429, 1) >= 0 || backoff(http.Header{}, 500, 1) != 2*time.Second || backoff(http.Header{"Retry-After": {"300"}}, 403, 0) >= 0 {
		t.Fatal("retry bounds")
	}
}
func TestPartialPagination(t *testing.T) {
	for _, mode := range []string{"page2", "duplicate", "broken", "null", "oversize", "truncated", "invalid", "limit"} {
		t.Run(mode, func(t *testing.T) {
			srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				switch mode {
				case "invalid":
					_, _ = io.WriteString(w, "[")
					return
				case "broken":
					_, _ = io.WriteString(w, "{}")
					return
				case "null":
					_, _ = io.WriteString(w, `{"total_count":1,"jobs":null}`)
					return
				case "oversize":
					_, _ = io.WriteString(w, "long")
					return
				case "truncated":
					w.Header().Set("Content-Length", "99")
					w.Header().Set("Retry-After", "0")
					_, _ = io.WriteString(w, "{")
					return
				}
				if r.URL.Query().Get("page") == "2" {
					w.WriteHeader(403)
					return
				}
				jobs := make([]jobItem, 100)
				for i := range jobs {
					jobs[i].ID = int64(i + 1)
				}
				if mode == "duplicate" {
					jobs[1].ID = 1
				}
				_ = json.NewEncoder(w).Encode(map[string]any{"total_count": 101, "jobs": jobs})
			}))
			defer srv.Close()
			c := client{base: srv.URL, http: srv.Client()}
			if mode == "oversize" {
				_, _ = c.get(t.Context(), "/", "jobs", 1)
			} else {
				limit := 1000
				if mode == "limit" {
					limit = 10
				}
				rows, _ := pages(t.Context(), &c, "/", "", "jobs", "jobs", limit, func(j jobItem) int64 { return j.ID })
				if mode == "page2" && len(rows) != 100 || mode == "duplicate" && len(rows) != 99 || mode == "limit" && len(rows) != 10 {
					t.Fatal(len(rows))
				}
			}
			if len(c.issues) == 0 {
				t.Fatal("silent failure")
			}
		})
	}
}
func TestInventoryThroughBundle(t *testing.T) {
	const name = "lab/repo"
	head := strings.Repeat("a", 40)
	var calls atomic.Int32
	z := zipData(t, "build.txt")
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "GET" || r.Header.Get("X-GitHub-Api-Version") != "2026-03-10" {
			t.Error("wrong contract")
		}
		w.Header().Set("Content-Type", "application/json")
		path := r.URL.Path
		switch {
		case path == "/repos/lab/repo":
			_, _ = io.WriteString(w, `{"id":887,"full_name":"lab/repo"}`)
		case path == "/repos/lab/repo/actions/runs":
			if calls.Add(1) == 1 {
				w.Header().Set("Retry-After", "0")
				w.WriteHeader(429)
				return
			}
			if r.URL.Query().Get("created") == "" {
				t.Error("filter missing")
			}
			var runs []runItem
			for id := int64(1); id <= 4; id++ {
				runs = append(runs, runItem{ID: id, Head: head, Path: ".github/workflows/demo.yml", Created: "2025-01-01T00:00:00Z", Attempt: 2, Event: "push"})
			}
			_ = json.NewEncoder(w).Encode(map[string]any{"total_count": len(runs), "workflow_runs": runs})
		case strings.Contains(path, "/contents/"):
			if r.URL.Query().Get("ref") != head {
				t.Error("mutable revision")
			}
			_ = json.NewEncoder(w).Encode(map[string]string{"encoding": "base64", "content": base64.StdEncoding.EncodeToString([]byte("jobs:\n  build:\n    steps:\n      - uses: lab/probe@v1\n"))})
		case strings.Contains(path, "/attempts/"):
			var id, n int
			if _, e := fmt.Sscanf(path, "/repos/lab/repo/actions/runs/%d/attempts/%d", &id, &n); e != nil {
				t.Error(e)
			}
			switch {
			case strings.HasSuffix(path, "/logs"):
				_, _ = w.Write(z)
			case strings.HasSuffix(path, "/jobs"):
				_, _ = fmt.Fprintf(w, `{"total_count":1,"jobs":[{"id":%d,"run_id":%d,"run_attempt":%d,"name":"build","conclusion":"success","steps":[{"name":"Set up job","number":1,"started_at":"2025-01-01T00:00:00Z","completed_at":"2025-01-01T00:00:04Z","conclusion":"success"},{"name":"Run lab/probe@v1","number":2,"started_at":"2025-01-01T00:00:06Z","completed_at":"2025-01-01T00:00:11Z","conclusion":"success"}]}]}`, 10*id+n, id, n)
			default:
				_ = json.NewEncoder(w).Encode(runItem{ID: int64(id), Head: head, Attempt: n, Started: "2025-01-01T00:00:00Z"})
			}
		case strings.Contains(path, "/actions/jobs/"):
			_, _ = io.WriteString(w, testLog)
		default:
			t.Error("unexpected request")
			w.WriteHeader(404)
		}
	}))
	defer srv.Close()
	o := Options{Repo: name, Since: "2024-12-01T00:00:00Z", Concurrency: 3, Timeout: 10 * time.Second, MaxRuns: 20, Archive: true, Output: filepath.Join(t.TempDir(), "case")}
	clientForTest := func() *client { return &client{http: srv.Client(), base: srv.URL + "/repos/" + name} }
	begin := time.Now()
	s, e := clientForTest().collect(t.Context(), o)
	elapsed := time.Since(begin)
	if e != nil || len(s.Issues) != 1 || !s.Issues[0].Recovered {
		t.Fatalf("issues %v %v", s.Issues, e)
	}
	p, e := incidents.Load("synthetic")
	if e != nil {
		t.Fatal(e)
	}
	result := analysis.Analyze(s, p)
	if len(result.Findings) != 8 || result.Affected || !result.Alert || len(result.Gaps) != 8 {
		t.Fatalf("%+v", result.Gaps)
	}
	o.Resume = true
	begin = time.Now()
	next, e := clientForTest().collect(t.Context(), o)
	if e != nil || next.Requests != 2 || len(next.Runs) != 4 {
		t.Fatal(e, next.Requests)
	}
	t.Logf("local REST fixture · 3 workers · 4 runs · first %v / %d calls · resume %v / %d calls", elapsed, s.Requests, time.Since(begin), next.Requests)
	saved, e := bundle.Save(o.Output, s, p)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = bundle.Verify(o.Output, saved.Digest, true); e != nil {
		t.Fatal(e)
	}
}
func TestCancellation(t *testing.T) {
	o := Options{Repo: "lab/test", Output: filepath.Join(t.TempDir(), "case"), Timeout: time.Second, Concurrency: 1}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	c := client{base: "https://example.invalid", http: http.DefaultClient}
	if _, e := c.collect(ctx, o); e == nil || c.requests != 0 {
		t.Fatal("cancellation")
	}
	files, _ := filepath.Glob(o.Output + ".checkpoint/interrupted-*.json")
	if len(files) != 1 {
		t.Fatal("missing ledger")
	}
	o.Resume = true
	o.Repo = "different/lab"
	if _, e := c.collect(ctx, o); e == nil {
		t.Fatal("invalid resume")
	}
}
func FuzzArchive(f *testing.F) {
	f.Add([]byte("invalid"))
	f.Fuzz(func(t *testing.T, b []byte) {
		if len(b) < 1<<20 {
			archiveOK(b, 1)
		}
	})
}

func TestRerunWindowAndBudget(t *testing.T) {
	o := Options{Repo: "lab/example", AttemptSince: "2025-02-01T00:00:00Z", AttemptUntil: "2025-02-03T00:00:00Z", Output: filepath.Join(t.TempDir(), "v2"), MaxRuns: 9, Timeout: time.Minute, Concurrency: 2, Budget: 9}
	head := strings.Repeat("b", 40)
	run := runItem{ID: 34, Head: head, Attempt: 4, Path: ".github/workflows/test.yml", Event: "push", Created: "2025-01-10T00:00:00Z"}
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		path := r.URL.Path
		switch {
		case path == "/":
			_, _ = io.WriteString(w, `{"id":19,"full_name":"lab/example"}`)
		case path == "/actions/runs":
			if r.URL.Query().Get("created") != "<="+o.AttemptUntil {
				t.Error("older parents hidden")
			}
			_ = json.NewEncoder(w).Encode(map[string]any{"total_count": 1, "workflow_runs": []runItem{run}})
		case strings.HasPrefix(path, "/contents/"):
			_ = json.NewEncoder(w).Encode(map[string]string{"encoding": "base64", "content": base64.StdEncoding.EncodeToString([]byte("jobs:\n  test:\n    steps:\n      - uses: lab/probe@v1\n"))})
		case path == "/actions/runs/34/attempts/2":
			w.WriteHeader(404)
		case path == "/actions/runs/34/attempts/3/jobs":
			_, _ = io.WriteString(w, `{"total_count":1,"jobs":[{"id":17,"run_id":34,"run_attempt":3,"name":"test","conclusion":"skipped"}]}`)
		case path == "/actions/runs/34/attempts/2/jobs":
			w.WriteHeader(404)
		case strings.HasSuffix(path, "/jobs"):
			t.Error("fetched excluded jobs")
			w.WriteHeader(404)
		default:
			var n int
			if _, e := fmt.Sscanf(path, "/actions/runs/34/attempts/%d", &n); e != nil {
				t.Error(e)
				return
			}
			_ = json.NewEncoder(w).Encode(runItem{ID: 34, Head: head, Attempt: n, Started: map[int]string{1: run.Created, 3: o.AttemptSince, 4: "2025-03-01T00:00:00Z"}[n]})
		}
	}))
	defer srv.Close()
	collect := func() *client { return &client{http: srv.Client(), base: srv.URL} }
	s, e := collect().collect(t.Context(), o)
	if e != nil || len(s.Runs) != 1 || s.Requests != 8 {
		t.Fatal(s.Requests, e)
	}
	h := s.Runs[0].History
	if len(h) != 3 || h[0].InWindow != "BEFORE" || h[1].InWindow != "IN_SCOPE" || len(h[1].Jobs) != 1 || h[2].InWindow != "AFTER" {
		t.Fatal(h)
	}
	pack, _ := incidents.Load("synthetic")
	report := analysis.Analyze(s, pack)
	if report.Coverage["attempts"].Observed != 3 || report.Coverage["excluded_attempts"].Observed != 2 || report.Decision != "ABSTAIN" {
		t.Fatal(report.Coverage)
	}
	o.Output = filepath.Join(t.TempDir(), "limit")
	o.Budget = 2
	s, e = collect().collect(t.Context(), o)
	if e != nil || s.Requests != 2 || !s.Scope.Exhausted || len(s.Issues) == 0 {
		t.Fatal(e, s.Issues)
	}
	o.Lookback = 24 * time.Hour
	if from, _ := o.inventory(); from != "2025-01-31T00:00:00Z" {
		t.Fatal(from)
	}
	o.Since = run.Created
	if o.ValidateBounds() == nil {
		t.Fatal("mixed time domains")
	}
	o.Since = ""
	if o.window("") != "UNKNOWN" || o.window(o.AttemptUntil) != "IN_SCOPE" {
		t.Fatal("inclusive bounds")
	}
}

func TestCacheCannotEraseGap(t *testing.T) {
	c := client{}
	if !c.cleanRun(1) {
		t.Fatal("empty ledger")
	}
	c.issue("/actions/runs/1/attempts/2/jobs/3", "invalid_step")
	if c.cleanRun(1) || !c.cleanRun(10) {
		t.Fatal("lost per-run issue")
	}
}
