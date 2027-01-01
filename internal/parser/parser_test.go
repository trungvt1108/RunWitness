package parser

import (
	"encoding/json"
	"os"
	"reflect"
	"slices"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/internal/model"
)

func TestWorkflowProjection(t *testing.T) {
	raw := `permissions: read-all
jobs:
  deploy:
    runs-on: [self-hosted, linux]
    permissions:
      contents: read
      id-token: write
    environment:
      name: production
    steps:
      - uses: actions/upload-artifact@v4
      - run: echo inert
        env:
          LABEL: ` + "$" + "{{ secrets.DEMO_KEY }}" + `
  build:
    permissions: {}
    steps: [{run: echo}]
`
	c := Workflow(raw)
	if c.Status != "ok" || len(c.Jobs) != 2 || !slices.Equal(c.Secrets, []string{"DEMO_KEY"}) || !slices.Equal(c.Permissions, []string{"read-all"}) {
		t.Fatalf("%+v", c)
	}
	d := c.Jobs[1]
	if !d.Publication || !d.Deployment || d.Runner != "self-hosted" || d.Environment != "production" || !slices.Equal(d.Permissions, []string{"contents:read", "id-token:write"}) || !slices.Equal(c.Jobs[0].Permissions, []string{"none"}) {
		t.Fatal(c)
	}
	for _, x := range []any{0, map[string]any{"contents": "admin"}} {
		if !slices.Equal(perms(x), []string{"UNKNOWN"}) {
			t.Fatal("unexpected effective permission")
		}
	}
	for _, tc := range []struct{ raw, want string }{
		{"", "missing_workflow"}, {"jobs: [", "parser_failure"}, {"jobs: {a: {}, a: {}}", "parser_failure"}, {"jobs: {a: {uses: owner/repo/.github/workflows/test.yml@v1}}", "unsupported_workflow"},
		{"jobs: {a: {steps: [{uses: ./composite}]}}", "unsupported_workflow"},
		{"jobs: {a: {steps: [{name: test, run: echo}, {name: test, uses: x/y@v1}]}}", "ambiguous_step_label"},
		{"jobs: {a: {steps: [{name: 'Pre Run x/y@v1', run: echo}, {uses: x/y@v1}]}}", "ambiguous_step_label"},
	} {
		if got := Workflow(tc.raw).Status; got != tc.want {
			t.Errorf("%q got %s, want %s", tc.raw, got, tc.want)
		}
	}
}
func TestLogFormsAndResourceLimits(t *testing.T) {
	const ts = "2025-01-01T00:00:00.00001Z "
	const begin = ts + "##[group]Download immutable action package 'test/act@v1'\n"
	sha := strings.Repeat("A", 40)
	raw := "\ufeff" + begin + ts + "Version: test\r\n" + ts + "Source commit SHA: " + sha + "\r\n" + ts + "##[endgroup]\n" + ts + "##[group]Run test/act@v1\n" + ts + "##[group]Run echo " + sha + "\n"
	j := model.Job{Log: raw, Status: "ok"}
	Log(&j)
	if j.Log != "" || j.Digest != model.Digest([]byte(raw)) || j.Status != "ok" || len(j.Events) != 2 || j.Events[0].Line != 3 || j.Events[0].SHA != strings.ToLower(sha) || j.Events[1].Kind != "group" {
		t.Fatal(j)
	}
	for _, tc := range []struct{ raw, want string }{
		{"", "missing"}, {"plain text", "unsupported_log"}, {"\xff", "parser_failure"}, {ts + strings.Repeat("x", 300000), "parser_failure"},
		{begin, "unsupported_log"}, {begin + ts + "##[endgroup]", "unsupported_log"}, {begin + ts + "Source commit SHA: unknown", "parser_failure"},
		{ts + "##[group]Download immutable action package incomplete", "unsupported_log"},
		{ts + "Download action repository 'x/y@v1'", "unsupported_log"}, {ts + "Download action repository 'invalid' (SHA:" + sha + ")", "unsupported_log"},
		{"invalid ##[group]Run test/act@v1\n" + ts + "ok", "unsupported_log"},
		{strings.Repeat(ts+"##[group]Run x/y@v1\n", 10001), "parser_failure"},
	} {
		j = model.Job{Log: tc.raw, Status: "ok"}
		Log(&j)
		if j.Log != "" || j.Status != tc.want {
			t.Errorf("size %d got %s expected %s", len(tc.raw), j.Status, tc.want)
		}
	}
	j = model.Job{Status: "denied", Log: raw, Events: []model.Event{{}}}
	Log(&j)
	if j.Log != "" || len(j.Events) != 0 {
		t.Fatal("log retained for unsuccessful fetch")
	}
	for _, v := range []string{"x\x1b[31m", "https://example.org", "a?sig", "first\nsecond", strings.Repeat("x", 300)} {
		if Label(v) != "[redacted]" {
			t.Errorf("unsafe label %q", v)
		}
	}
}
func TestImportNormalization(t *testing.T) {
	b, e := os.ReadFile("../../benchmarks/samples/data.json")
	if e != nil {
		t.Fatal(e)
	}
	original, e := Import(b)
	if e != nil {
		t.Fatal(e)
	}
	var raw model.Source
	if e = json.Unmarshal(b, &raw); e != nil {
		t.Fatal(e)
	}
	jobs := raw.Runs[0].History[0].Jobs
	slices.Reverse(jobs)
	for i := range jobs {
		slices.Reverse(jobs[i].Steps)
	}
	raw.Origin = "github"
	raw.Requests = 90
	encode := func() []byte {
		b, e := json.Marshal(raw)
		if e != nil {
			t.Fatal(e)
		}
		return b
	}
	again, e := Import(encode())
	if e != nil || !reflect.DeepEqual(original, again) {
		t.Fatalf("unstable projection %v", e)
	}
	if again.Runs[0].YAML != "" || again.Runs[0].History[0].Jobs[0].Log != "" || again.Origin != "import" {
		t.Fatal("raw or untrusted origin")
	}
	raw.Issues = []model.Issue{{Kind: "partial_pagination", Locator: "runs"}}
	if _, e = Import(encode()); e == nil {
		t.Fatal("nonempty collection ledger silently dropped")
	}
	raw.Issues = nil
	jobs[0].Status = "ok-if-trusted"
	for _, bad := range [][]byte{[]byte("broken"), []byte("{}"), encode()} {
		if _, e = Import(bad); e == nil {
			t.Fatal("invalid input passed")
		}
	}
}
func TestWorkflowStatusDeterministic(t *testing.T) {
	const definitions = "jobs:\n  a: {uses: org/project/.github/workflows/build.yml@v1}\n  b: {steps: [{name: shared, run: echo}, {name: shared, uses: a/b@v1}]}"
	first := Workflow(definitions)
	if first.Status == "ok" {
		t.Fatal("ambiguous workflow")
	}
	for range 32 {
		if !reflect.DeepEqual(first, Workflow(definitions)) {
			t.Fatal("workflow status depends on map traversal")
		}
	}
}
func FuzzLog(f *testing.F) {
	f.Add("timestamp ##[group]Run x/y@v1")
	f.Add("2025-01-01T00:00:00Z ##[group]Run x/y@v1\n")
	f.Fuzz(func(t *testing.T, data string) {
		j := model.Job{Log: data, Status: "ok"}
		Log(&j)
		if j.Log != "" {
			t.Fatal("raw log retained")
		}
		for _, e := range j.Events {
			if !model.ActionRE.MatchString(e.Action) || model.Time(e.Time).IsZero() {
				t.Fatal("invalid projection")
			}
		}
	})
}
