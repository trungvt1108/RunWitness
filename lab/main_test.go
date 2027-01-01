package main

import (
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
)

func testOptions(t *testing.T) options {
	return options{repo: "sample/demo", a: strings.Repeat("a", 40), b: strings.Repeat("b", 40), head: strings.Repeat("c", 40), count: 10, ledger: filepath.Join(t.TempDir(), "runs")}
}

func TestPrepare(t *testing.T) {
	o := testOptions(t)
	if err := o.run(t.Context()); err != nil {
		t.Fatal(err)
	}
	o.out = filepath.Join(t.TempDir(), "prepared")
	if err := o.run(t.Context()); err != nil {
		t.Fatal(err)
	}
	data, err := os.ReadFile(filepath.Join(o.out, ".github", "workflows", "lab.yml"))
	if err != nil || !strings.Contains(string(data), o.repo+"/probe@"+o.a) || strings.Contains(string(data), "SHA_") {
		t.Fatal("unresolved template")
	}
	pack, err := incidents.Load(filepath.Join(o.out, "synthetic.json"))
	if err != nil || len(pack.Components) != 1 || pack.Components[0].Path != "probe" {
		t.Fatal("invalid synthetic incident")
	}
	if err := o.run(t.Context()); err == nil {
		t.Fatal("overwrote directory")
	}
	o.out = ""
	o.confirm = "sample/other"
	if err := o.run(t.Context()); err == nil {
		t.Fatal("mismatched confirmation accepted")
	}
	o.repo = "sample/../../x"
	o.confirm = o.repo
	if err := o.run(t.Context()); err == nil {
		t.Fatal("invalid repository accepted")
	}
}

func TestDispatchProtocolOffline(t *testing.T) {
	o := testOptions(t)
	workflows, err := o.files()
	if err != nil {
		t.Fatal(err)
	}
	id, attempt := 0, 0
	var mode string
	cancelSent, dirty := false, false
	call := func(_ context.Context, method, path string, input, result any) error {
		decode := func(s string) error { return json.Unmarshal([]byte(s), result) }
		run := fmt.Sprintf("actions/runs/%d", id)
		switch {
		case strings.HasPrefix(path, "contents/"):
			if method != "GET" {
				t.Fatal("mutated remote contents")
			}
			file, _, _ := strings.Cut(strings.TrimPrefix(path, "contents/"), "?")
			body, ok := workflows[file]
			if !ok {
				body, err = templates.ReadFile(file)
				if err != nil {
					t.Fatal(err)
				}
			}
			if file == "probe/main.js" && strings.HasSuffix(path, o.b) {
				body = bytes.ReplaceAll(body, []byte("synthetic main A"), []byte("synthetic main B"))
			}
			if dirty {
				body = []byte("changed")
			}
			return decode(fmt.Sprintf(`{"type":"file","content":%q}`, base64.StdEncoding.EncodeToString(body)))
		case path == "commits/main":
			return decode(fmt.Sprintf(`{"sha":%q}`, o.head))
		case (path == "actions/workflows/lab.yml/dispatches" || path == "actions/workflows/reuse.yml/dispatches") && method == "POST":
			mode = "reuse"
			if ins, ok := input.(map[string]any)["inputs"]; ok {
				mode = ins.(map[string]string)["mode"]
			}
			id++
			attempt = 1
			return decode(fmt.Sprintf(`{"workflow_run_id":%d}`, id))
		case path == run:
			status, conclusion := "completed", "success"
			if mode == "failure" || mode == "partial" && attempt == 1 {
				conclusion = "failure"
			}
			if mode == "cancel" {
				if !cancelSent {
					status = "in_progress"
				} else {
					conclusion = "cancelled"
				}
			}
			return decode(fmt.Sprintf(`{"head_sha":%q,"status":%q,"run_attempt":%d,"conclusion":%q}`, o.head, status, attempt, conclusion))
		case path == run+"/attempts/1/jobs?per_page=100":
			return decode(`{"jobs":[{"steps":[{"name":"Wait for cancellation","status":"in_progress"}]}]}`)
		case path == run+"/cancel" && mode == "cancel" && method == "POST":
			cancelSent = true
			return nil
		case path == run+"/rerun-failed-jobs" && mode == "partial", path == run+"/rerun" && mode == "full":
			attempt++
			return nil
		}
		return fmt.Errorf("unexpected %s %s", method, path)
	}
	if err := o.dispatch(t.Context(), call, 0); err != nil {
		t.Fatal(err)
	}
	if !cancelSent || id != 10 {
		t.Fatal("dispatch sequence incomplete")
	}
	data, err := os.ReadFile(o.ledger)
	if err != nil {
		t.Fatal(err)
	}
	rows, err := parseLedger(strings.NewReader(string(data)), o.repo)
	if err != nil || len(rows) != 10 || rows[4].Mode != "partial" {
		t.Fatal("ledger incomplete")
	}
	if _, err := parseLedger(strings.NewReader(string(data)+string(data)), o.repo); err == nil {
		t.Fatal("duplicate accepted")
	}
	dirty = true
	if err := o.preflight(t.Context(), call); err == nil {
		t.Fatal("changed probe accepted")
	}
}

func TestCheckObservations(t *testing.T) {
	o := testOptions(t)
	r := record{o.repo, 101, "success", o.head}
	action := o.repo + "/probe@" + o.a
	job := model.Job{ID: 321, Name: "probe", Conclusion: "success", Status: "ok", Digest: model.Digest(nil)}
	time := "2026-01-01T00:00:00Z"
	job.Steps = []model.Step{{Number: 1, Name: "Set up job", Conclusion: "success"}, {Number: 2, Name: "Pre Run " + action, Conclusion: "success"}, {Number: 3, Name: "Run " + action, Conclusion: "success"}, {Number: 4, Name: "Post Run " + action, Conclusion: "success"}}
	job.Events = []model.Event{{Line: 1, Time: time, Kind: "resolve", Action: o.repo + "@" + o.a, SHA: o.a}, {Line: 2, Time: time, Kind: "group", Action: action}}
	config := model.Config{Digest: model.Digest(nil), Status: "ok", Jobs: []model.Definition{{Key: "probe", Uses: []model.Use{{Action: action}}}}}
	run := model.Run{ID: 101, Head: o.head, Attempts: 1, Created: time, Workflow: ".github/workflows/lab.yml", Config: config, History: []model.Attempt{{Number: 1, Expected: 1, Archive: model.Digest(nil), Jobs: []model.Job{job}}}}
	if issues := inspect(r, run); len(issues) != 0 {
		t.Fatal(issues)
	}
	dir := t.TempDir()
	save := func(path string, v any) {
		data, err := json.Marshal(v)
		if err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	save(o.ledger, r)
	save(filepath.Join(dir, "source.json"), model.Source{Version: "1", Repo: o.repo, Origin: "github", Collected: time, Expected: 1, Runs: []model.Run{run}})
	save(filepath.Join(dir, "report.json"), map[string]any{"findings": []map[string]any{{"run": 101, "attempt": 1, "verdict": "KNOWN_BAD_EXECUTION"}}})
	o.check = dir
	if err := o.run(t.Context()); err != nil {
		t.Fatal(err)
	}
	run.History[0].Jobs[0].Events = nil
	if !slices.Contains(inspect(r, run), "missing resolve or group marker") {
		t.Fatal("lost marker silently ignored")
	}
	r.Mode = "partial"
	save(o.ledger, r)
	if err := o.run(t.Context()); err == nil {
		t.Fatal("missing rerun ignored")
	}
}

type localRoundTrip func(*http.Request) (*http.Response, error)

func (rt localRoundTrip) RoundTrip(req *http.Request) (*http.Response, error) { return rt(req) }

func TestDispatchTransportOffline(t *testing.T) {
	for _, code := range []int{200, 302, 403, 500} {
		calls := 0
		g := github{repo: "sample/demo", transport: localRoundTrip(func(req *http.Request) (*http.Response, error) {
			calls++
			if req.URL.Host != "api.github.com" || req.URL.Scheme != "https" || req.URL.Path != "/repos/sample/demo/actions/workflows/lab.yml/dispatches" || req.Method != "POST" || req.Header.Get("X-GitHub-Api-Version") != "2026-03-10" {
				t.Fatal("request escaped intended API scope")
			}
			body, err := io.ReadAll(req.Body)
			if err != nil || strings.TrimSpace(string(body)) != `{"ref":"main"}` {
				t.Fatal("unexpected dispatch request")
			}
			return &http.Response{StatusCode: code, Header: http.Header{"Location": {"https://example.org/blocked"}}, Body: io.NopCloser(strings.NewReader(`{"workflow_run_id":123}`))}, nil
		})}
		var result map[string]int
		err := g.call(t.Context(), "POST", "actions/workflows/lab.yml/dispatches", map[string]string{"ref": "main"}, &result)
		if calls != 1 || (err == nil) != (code == 200) || code == 200 && result["workflow_run_id"] != 123 {
			t.Fatal("unexpected response or retry")
		}
	}
}

func TestDispatchRefusal(t *testing.T) {
	o := testOptions(t)
	changedBranch := func(_ context.Context, method, path string, _ any, out any) error {
		if method != "GET" || path != "commits/main" {
			t.Fatal("attempted write with unreviewed revision")
		}
		return json.Unmarshal([]byte(`{"sha":"unreviewed"}`), out)
	}
	if err := o.once(t.Context(), changedBranch, nil, "success", 0); err == nil {
		t.Fatal("accepted wrong revision")
	}
	o.count = 101
	if err := o.run(t.Context()); err == nil {
		t.Fatal("accepted too many dispatches")
	}
	o.count = 1
	o.out = t.TempDir()
	o.confirm = o.repo
	if err := o.run(t.Context()); err == nil {
		t.Fatal("accepted live opt-in during local preparation")
	}
	o.check = "unused"
	if err := o.run(t.Context()); err == nil {
		t.Fatal("accepted live opt-in during offline check")
	}
}
