package cli

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
)

const (
	input = "../../benchmarks/samples/data.json"
	pack  = "../../benchmarks/samples/incident.json"
)

func invoke(t *testing.T, want int, fetch Fetch, args ...string) string {
	t.Helper()
	var out, diagnostic bytes.Buffer
	got := Run(t.Context(), args, &out, &diagnostic, fetch)
	if got != want {
		t.Fatalf("%q got exit %d expected %d stderr %s", args, got, want, diagnostic.String())
	}
	if want >= 4 && diagnostic.Len() == 0 {
		t.Fatal("missing error for", args)
	}
	return out.String()
}
func noFetch(t *testing.T) Fetch {
	return func(context.Context, Options) (model.Source, error) {
		t.Fatal("unexpected network operation")
		return model.Source{}, nil
	}
}
func TestOfflineCLI(t *testing.T) {
	offline := noFetch(t)
	for _, args := range [][]string{{}, {"--help"}, {"version"}, {"doctor", "--verbose"}, {"incidents", "list"}, {"incidents", "validate", pack}} {
		if got := invoke(t, 0, offline, args...); got == "" || strings.Contains(got, "\x1b") {
			t.Fatal("unexpected plain result", args)
		}
	}
	dir := filepath.Join(t.TempDir(), "exercise")
	out := invoke(t, 0, offline, "--offline", "demo", "--output", dir, "--json", "--debug")
	var r analysis.Report
	if err := json.Unmarshal([]byte(out), &r); err != nil || len(r.Findings) != 4 || !r.Alert || len(r.Gaps) == 0 {
		t.Fatal("bad demo", err)
	}
	for i, want := range []string{"KNOWN_BAD_DOWNLOAD", "SKIPPED_ACTION", "INCONCLUSIVE", "CONFLICTING_EVIDENCE"} {
		if f := r.Findings[i]; f.Verdict != want || f.Attempt != 1 {
			t.Fatal(i, f)
		}
	}
	c, e := bundle.Verify(dir, "", true)
	if e != nil {
		t.Fatal(e)
	}
	if !strings.Contains(invoke(t, 0, offline, "verify", dir, "--digest", c.Digest, "--strict"), "trusted digest matched") {
		t.Fatal("no anchor distinction")
	}
	if !strings.Contains(invoke(t, 0, offline, "verify", dir), "self-consistent") {
		t.Fatal("no self check distinction")
	}
	invoke(t, 4, offline, "verify", dir, "--digest", strings.Repeat("0", 64))
	for _, args := range [][]string{
		{"explain", r.Findings[0].ID, "--bundle", dir}, {"coverage", dir}, {"gaps", dir}, {"export", dir}, {"report", dir, "--json"}, {"compare", dir, dir, "--json"},
	} {
		if v := invoke(t, 0, offline, args...); !json.Valid([]byte(v)) {
			t.Fatal("invalid JSON", args)
		}
	}
	if v := invoke(t, 3, offline, "analyze", dir, "--quiet"); v != "" {
		t.Fatal("quiet output")
	}
	next := filepath.Join(t.TempDir(), "next")
	invoke(t, 2, offline, "analyze", dir, "--incident", pack, "--output", next)
	invoke(t, 7, offline, "analyze", dir, "--output", dir)
	invoke(t, 7, offline, "demo", "--output", dir)
	invoke(t, 5, offline, "explain", "unknown", "--bundle", dir)
	invoke(t, 4, offline, "analyze", dir, "--incident", "absent")
	invoke(t, 4, offline, "compare", dir, "absent")
	invoke(t, 4, offline, "compare", "absent", dir)
	for _, format := range []string{"text", "markdown", "html", "json"} {
		file := filepath.Join(t.TempDir(), "export")
		text := invoke(t, 0, offline, "export", dir, "--format", format)
		invoke(t, 0, offline, "report", dir, "--format", format, "--output", file)
		got, e := os.ReadFile(file)
		if e != nil || len(got) == 0 || text != string(got) {
			t.Fatal(format, e)
		}
		invoke(t, 7, offline, "report", dir, "--output", file)
	}
	invoke(t, 5, offline, "report", dir, "--format", "csv")
	invoke(t, 0, offline, "report", dir)
}
func TestImportAndValidation(t *testing.T) {
	offline := noFetch(t)
	d := filepath.Join(t.TempDir(), "sample")
	raw := invoke(t, 3, offline, "import", input, "--incident", pack, "--json", "--output", d)
	if !json.Valid([]byte(raw)) {
		t.Fatal("non-JSON import")
	}
	invoke(t, 7, offline, "import", input, "--incident", pack, "--output", d)
	invoke(t, 4, offline, "import", "missing", "--incident", pack, "--output", d)
	invoke(t, 4, offline, "import", pack, "--incident", pack, "--output", d)
	invoke(t, 4, offline, "import", input, "--incident", "missing", "--output", d)
	invoke(t, 4, offline, "incidents", "validate", "missing")
	invoke(t, 4, offline, "verify", "missing")
	if got := invoke(t, 0, offline, "analyze", d, "--incident", "synthetic"); !strings.Contains(got, "NO_MATCH_OBSERVED") {
		t.Fatal("unexpected reanalysis")
	}
}
func TestBadUsageNeverFetches(t *testing.T) {
	for _, args := range [][]string{
		{"--no-such-flag"}, {"--output"}, {"version", "extra"}, {"doctor", "--strict"}, {"demo", "extra"}, {"incidents"}, {"collect"}, {"import", input}, {"compare", "only"}, {"explain", "id"}, {"analyze"}, {"unknown"}, {"verify", "dir", "--digest", "abc"}, {"verify", "dir", "--digest="}, {"collect", "--repo", "a/b", "--request-budget", "0"}, {"collect", "--repo", "a/b", "--lookback", "2h"},
		{"scan", "--repo", "a/b", "--output", "--offline"}, {"collect", "--offline", "--repo=a/b"}, {"scan", "--repo", "../a"}, {"scan", "--repo", "a/b", "--since", "invalid"}, {"scan", "--repo", "a/b", "--concurrency", "0"}, {"scan", "--repo", "a/b", "--timeout", "bad"},
	} {
		invoke(t, 5, noFetch(t), args...)
	}
}
func TestOnlineDispatchAndFailures(t *testing.T) {
	d := filepath.Join(t.TempDir(), "evidence")
	c, e := demo("")
	if e != nil {
		t.Fatal(e)
	}
	var called bool
	collect := func(_ context.Context, o Options) (model.Source, error) {
		if !o.Archive || o.Repo != "lab/example" || o.Output != d || o.Concurrency != 2 {
			t.Fatal("lost collector options")
		}
		called = true
		return c.Source, nil
	}
	invoke(t, 3, collect, "scan", "--repo", "lab/example", "--archive", "--incident", "synthetic", "--concurrency=2", "--output", d)
	if !called {
		t.Fatal("no collect")
	}
	invoke(t, 6, func(context.Context, Options) (model.Source, error) { return model.Source{}, errors.New("interrupted") }, "collect", "--repo", "lab/example")
	invoke(t, 6, func(context.Context, Options) (model.Source, error) {
		s := c.Source
		s.Runs = nil
		s.Expected = -1
		s.Issues = []model.Issue{{Locator: "runs", Kind: "denied"}}
		return s, nil
	}, "collect", "--repo", "lab/example", "--output", filepath.Join(t.TempDir(), "partial"))
}

type failWrite struct{}

func (failWrite) Write([]byte) (int, error) { return 0, io.ErrClosedPipe }
func TestClosedPipe(t *testing.T) {
	code := Run(t.Context(), []string{"demo"}, failWrite{}, io.Discard, noFetch(t))
	if code != 7 {
		t.Fatal("write error ignored", code)
	}
}
