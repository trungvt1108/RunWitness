package analysis

import (
	"reflect"
	"slices"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
)

const (
	action    = "lab/probe@v1"
	sha       = "1111111111111111111111111111111111111111"
	start     = "2025-01-01T00:00:00Z"
	setup     = "2025-01-01T00:00:03Z"
	boundary  = "2025-01-01T00:00:09Z"
	mainStart = "2025-01-01T00:00:10Z"
	running   = "2025-01-01T00:00:13.9999999Z"
	end       = "2025-01-01T00:00:13Z"
)

func sample(t *testing.T) (model.Source, incidents.Pack) {
	t.Helper()
	p, e := incidents.Load("synthetic")
	if e != nil {
		t.Fatal(e)
	}
	c := parser.Workflow("jobs:\n  compile:\n    steps:\n      - uses: " + action + "\n")
	j := model.Job{ID: 777, Name: "compile (ubuntu, 16)", Conclusion: "success", Status: "ok",
		Log:   setup + " Download action repository '" + action + "' (SHA:" + sha + ")\n" + running + " ##[group]Run " + action + "\n",
		Steps: []model.Step{{Number: 1, Name: "Set up job", Conclusion: "success", Start: start, End: boundary}, {Number: 2, Name: "Run " + action, Conclusion: "success", Start: mainStart, End: end}}}
	parser.NormalizeJob(&j)
	a := model.Attempt{Number: 1, Expected: 1, Jobs: []model.Job{j}}
	r := model.Run{ID: 19, Workflow: ".github/workflows/pr.yml", Created: start, Config: c, Attempts: 1, History: []model.Attempt{a}}
	s := model.Source{Version: "1", Origin: "synthetic", Collected: start, Repo: "lab/example", Runs: []model.Run{r}, Expected: 1}
	if err := s.Validate(); err != nil {
		t.Fatal(err)
	}
	return s, p
}
func assertLinks(t *testing.T, r Report) {
	t.Helper()
	evidence := map[string]bool{}
	for _, ev := range r.Evidence {
		if evidence[ev.ID] {
			t.Fatal("duplicate evidence", ev.ID)
		}
		evidence[ev.ID] = true
	}
	findings := map[string]bool{}
	for _, f := range r.Findings {
		if len(f.Evidence) == 0 || findings[f.ID] {
			t.Fatal("unlinked or duplicate", f.ID)
		}
		findings[f.ID] = true
		for _, e := range f.Evidence {
			if !evidence[e] {
				t.Fatal("missing link", e)
			}
		}
	}
}
func hasGap(r Report, kind string) bool {
	return slices.ContainsFunc(r.Gaps, func(g Gap) bool { return g.Kind == kind })
}

func TestVerdictTable(t *testing.T) {
	for _, v := range []struct {
		execution, match string
		prepared         bool
		verdict, rule    string
	}{
		{"CONFLICTING", "EXACT_KNOWN_BAD_MATCH", true, "CONFLICTING_EVIDENCE", "RW01"},
		{"SKIPPED", "EXACT_KNOWN_BAD_MATCH", true, "SKIPPED_ACTION", "RW02"},
		{"OBSERVED", "EXACT_KNOWN_BAD_MATCH", true, "KNOWN_BAD_DOWNLOAD", "RW04"},
		{"NOT_OBSERVED", "EXACT_KNOWN_BAD_MATCH", true, "KNOWN_BAD_DOWNLOAD", "RW04"},
		{"UNKNOWN", "POTENTIAL_MATCH", false, "POTENTIAL_EXPOSURE", "RW05"},
		{"OBSERVED", "EXACT_KNOWN_BAD_MATCH", false, "POTENTIAL_EXPOSURE", "RW05"},
		{"OBSERVED", "NO_KNOWN_MATCH", true, "NO_MATCH_OBSERVED", "RW06"},
		{"UNKNOWN", "NO_KNOWN_MATCH", true, "INCONCLUSIVE", "RW07"},
	} {
		got, rule, reason := Decide(v.execution, v.match, v.prepared)
		if got != v.verdict || rule != v.rule || reason == "" {
			t.Errorf("case %+v got %s %s %q", v, got, rule, reason)
		}
	}
}
func TestAttributionCounterexamples(t *testing.T) {
	for _, tc := range []struct {
		name         string
		edit         func(*model.Job)
		verdict, gap string
	}{
		{"download only", func(j *model.Job) { j.Events = j.Events[:1] }, "KNOWN_BAD_DOWNLOAD", "ambiguous_attribution"},
		{"failed setup", func(j *model.Job) { j.Steps[0].Conclusion = "failure" }, "POTENTIAL_EXPOSURE", "unconfirmed_preparation"},
		{"skipped", func(j *model.Job) { j.Events = j.Events[:1]; j.Steps[1].Conclusion = "skipped" }, "SKIPPED_ACTION", ""},
		{"skipped with group", func(j *model.Job) { j.Steps[1].Conclusion = "skipped" }, "CONFLICTING_EVIDENCE", "conflict"},
		{"other revision", func(j *model.Job) { j.Events[0].SHA = strings.Repeat("d", 40) }, "NO_MATCH_OBSERVED", ""},
		{"two resolutions", func(j *model.Job) {
			ev := j.Events[0]
			ev.Line = 3
			ev.SHA = strings.Repeat("d", 40)
			j.Events = append(j.Events, ev)
		}, "CONFLICTING_EVIDENCE", "conflict"},
		{"duplicate group", func(j *model.Job) { ev := j.Events[1]; ev.Line = 3; j.Events = append(j.Events, ev) }, "KNOWN_BAD_DOWNLOAD", "ambiguous_attribution"},
		{"outside step", func(j *model.Job) { j.Events[1].Time = "2025-01-01T00:00:14Z" }, "KNOWN_BAD_DOWNLOAD", "ambiguous_boundary"},
		{"overlap", func(j *model.Job) { j.Steps[0].End = end }, "KNOWN_BAD_DOWNLOAD", "ambiguous_boundary"},
		{"log spoof", func(j *model.Job) { j.Events[0].Time = running }, "POTENTIAL_EXPOSURE", "untrusted_resolution"},
		{"renamed", func(j *model.Job) { j.Steps[1].Name = "[redacted]" }, "KNOWN_BAD_DOWNLOAD", "ambiguous_group"},
		{"no setup", func(j *model.Job) { j.Steps = j.Steps[1:] }, "POTENTIAL_EXPOSURE", "missing_setup"},
		{"unknown outcome", func(j *model.Job) { j.Steps[1].Conclusion = "" }, "KNOWN_BAD_DOWNLOAD", "missing_step_outcome"},
		{"unobserved", func(j *model.Job) { j.Status = "expired"; j.Events = nil; j.Steps = nil }, "POTENTIAL_EXPOSURE", "missing_steps"},
		{"unavailable", func(j *model.Job) { j.Status = "denied"; j.Events = nil }, "POTENTIAL_EXPOSURE", "denied_log"},
		{"parser", func(j *model.Job) { j.Status = "parser_failure"; j.Events = nil }, "POTENTIAL_EXPOSURE", "parser_failure"},
		{"post lookalike", func(j *model.Job) { j.Steps[1].Name = "Post Run " + action }, "KNOWN_BAD_DOWNLOAD", "ambiguous_group"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			tc.edit(&s.Runs[0].History[0].Jobs[0])
			r := Analyze(s, p)
			assertLinks(t, r)
			if r.Affected || len(r.Findings) != 1 || r.Findings[0].Verdict != tc.verdict {
				t.Fatalf("unexpected classification %+v", r.Findings)
			}
			if tc.gap != "" && !hasGap(r, tc.gap) {
				t.Errorf("missing gap %s, got %+v", tc.gap, r.Gaps)
			}
		})
	}
}
func TestLifecycleAndRepeatedSteps(t *testing.T) {
	for _, state := range []string{"success", "failure", "cancelled"} {
		s, p := sample(t)
		j := &s.Runs[0].History[0].Jobs[0]
		j.Steps[1].Conclusion = state
		if state == "cancelled" {
			j.Conclusion = state
		}
		r := Analyze(s, p)
		if !r.Alert || r.Findings[0].Execution != "REPORTED" || r.Findings[0].Window != "OVERLAP" {
			t.Fatal(state, r.Findings)
		}
		if state == "cancelled" && (r.Code() != 3 || r.Jobs[0].Progress != "TARGET_BOUNDARY_UNKNOWN") {
			t.Fatal("fully recorded terminal cancellation lost its observed handler")
		}
	}
	s, p := sample(t)
	j := &s.Runs[0].History[0].Jobs[0]
	j.Steps[1].Name = "Pre Run " + action
	j.Steps = append(j.Steps, model.Step{Number: 3, Name: "Run " + action, Conclusion: "skipped"})
	r := Analyze(s, p)
	assertLinks(t, r)
	if !r.Alert || len(r.Findings) != 2 || r.Findings[0].Stage != "pre" || r.Findings[1].Verdict != "SKIPPED_ACTION" {
		t.Fatal(r.Findings)
	}
	j.Steps[1].Name = "Run " + action
	d := &s.Runs[0].Config.Jobs[0]
	d.Uses = append(d.Uses, d.Uses[0])
	r = Analyze(s, p)
	assertLinks(t, r)
	if len(r.Findings) != 2 || !r.Alert {
		t.Fatal(r.Findings)
	}
	for _, e := range r.Evidence {
		if e.Type == "group" && slices.Contains(r.Findings[1].Evidence, e.ID) {
			t.Fatal("group cited by wrong step")
		}
	}
}
func TestComponentScope(t *testing.T) {
	s, p := sample(t)
	a := "lab/probe/sub@v1"
	s.Runs[0].Config.Jobs[0].Uses[0].Action = a
	j := &s.Runs[0].History[0].Jobs[0]
	j.Events[1].Action = a
	j.Steps[1].Name = "Run " + a
	r := Analyze(s, p)
	if len(r.Findings) != 1 || r.Affected || !hasGap(r, "unsupported_component") {
		t.Fatal(r.Findings)
	}
	p.Components[0].Path = "sub"
	if r = Analyze(s, p); !r.Alert || len(r.Findings) != 1 {
		t.Fatal(r.Findings)
	}
	p.Confidence = "limited"
	if r = Analyze(s, p); r.Affected || !hasGap(r, "incomplete_incident") {
		t.Fatal(r.Findings)
	}
	p.Components[0].Repo = "lab/probes"
	if r = Analyze(s, p); len(r.Findings) > 0 || r.Alert {
		t.Fatal(r.Findings)
	}
}
func TestCoverageAndEvidenceProperties(t *testing.T) {
	s, p := sample(t)
	p.End = "2024-01-01T00:00:00Z"
	p.Start = ""
	baseline := Analyze(s, p)
	if baseline.Code() != 3 || baseline.Findings[0].Window != "OUTSIDE" {
		t.Fatal("time excluded exact IOC")
	}
	s.Runs[0].Attempts = 2
	r := Analyze(s, p)
	if !r.Alert || r.Code() != 3 || r.Coverage["attempts"].Expected != 2 || !hasGap(r, "missing_attempt") || r.Coverage["jobs"].Status != "UNKNOWN" {
		t.Fatal(r.Coverage)
	}
	s.Runs[0].History = append(s.Runs[0].History, model.Attempt{Number: 2, Expected: 2})
	if !hasGap(Analyze(s, p), "missing_jobs") {
		t.Fatal("missing jobs passed")
	}
	s.Expected = -1
	if Analyze(s, p).Coverage["inventory"].Status != "UNKNOWN" {
		t.Fatal("invented inventory")
	}
	s.Runs = nil
	if r = Analyze(s, p); r.Code() != 2 || r.Completeness != "UNKNOWN" {
		t.Fatal(r)
	}
	s, p = sample(t)
	s.Issues = []model.Issue{{Kind: "http_503", Locator: "runs", Recovered: true}}
	if !reflect.DeepEqual(Analyze(s, p), AnalyzeWithoutIssue(s, p)) {
		t.Fatal("recovered error changed verdict")
	}
	s.Issues[0].Recovered = false
	if r = Analyze(s, p); r.Code() != 3 || r.Coverage["inventory"].Status != "UNKNOWN" {
		t.Fatal(r.Coverage)
	}
	s, p = sample(t)
	s.Runs[0].Config.Status = "uncertain_revision"
	if r = Analyze(s, p); r.Affected || !hasGap(r, "ambiguous_job") || !hasGap(r, "unresolved_declaration") {
		t.Fatal(r.Findings)
	}
}
func AnalyzeWithoutIssue(s model.Source, p incidents.Pack) Report {
	s.Issues = nil
	return Analyze(s, p)
}

func TestEventOrderProperty(t *testing.T) {
	s, p := sample(t)
	j := &s.Runs[0].History[0].Jobs[0]
	for i := 0; i < 64; i++ {
		ev := j.Events[0]
		ev.Line = i + 3
		if i%2 == 0 {
			ev.Action = "other/project@v1"
		}
		j.Events = append(j.Events, ev)
		a := Analyze(s, p)
		slices.Reverse(j.Events)
		b := Analyze(s, p)
		if len(a.Findings) != 1 || len(b.Findings) != 1 || a.Verdict != b.Verdict || !b.Alert {
			t.Fatalf("iteration %d", i)
		}
	}
}
func TestRoundedAndExtraGroups(t *testing.T) {
	s, p := sample(t)
	j := &s.Runs[0].History[0].Jobs[0]
	j.Steps[0].End = end
	j.Steps[1].Start = end
	j.Steps[1].End = end
	j.Steps[1].Number = 3
	j.Steps = append(j.Steps[:1], model.Step{Number: 2, Name: "Pre Run " + action, Start: end, End: end, Conclusion: "success"}, j.Steps[1])
	j.Log = setup + " Download action repository '" + action + "' (SHA:" + sha + ")\n" + running + " ##[group]Run " + action + "\n" + running + " ##[group]Run " + action + "\n"
	parser.NormalizeJob(j)
	if r := Analyze(s, p); !r.Alert || len(r.Findings) != 2 || r.Findings[1].Stage != "main" {
		t.Fatal(r.Gaps)
	}
	j.Log = setup + " Download action repository '" + action + "' (SHA:" + sha + ")\n" + running + " ##[group]Run " + action + "\n"
	parser.NormalizeJob(j)
	if r := Analyze(s, p); r.Affected || !hasGap(r, "ambiguous_boundary") {
		t.Fatal("invented second handler")
	}
}
func TestTerminalEvidenceAndIndependentJob(t *testing.T) {
	for _, why := range []string{"fail_fast", "concurrency", "workflow", "operator", "unverified"} {
		s, p := sample(t)
		a := &s.Runs[0].History[0]
		j := a.Jobs[0]
		j.ID++
		j.Conclusion = "cancelled"
		j.CancelSource = why
		j.Status = "expired"
		j.Steps = nil
		j.Events = nil
		a.Jobs = append(a.Jobs, j)
		a.Expected++
		r := Analyze(s, p)
		if !r.Alert || r.Target != "UNRESOLVED" || !hasGap(r, "unfinished_job") || r.Jobs[0].Scope != "PARTIAL" || r.Jobs[1].Scope != "PARTIAL" {
			t.Fatal(r.Gaps)
		}
		if why == "unverified" && r.Jobs[1].Cause != "UNKNOWN" {
			t.Fatal(r.Jobs[1])
		}
	}
	for _, stage := range []string{"setup", "cleanup", "timeout", "later", "earlier", "before-start"} {
		s, p := sample(t)
		j := &s.Runs[0].History[0].Jobs[0]
		j.Conclusion = "cancelled"
		switch stage {
		case "before-start":
			j.Steps = nil
			j.Events = nil
			j.Status = "missing"
		case "setup":
			j.Steps[0].Conclusion = "cancelled"
			j.Steps[1].Conclusion = "skipped"
			j.Events = nil
		case "earlier":
			j.Steps[1] = model.Step{Name: "Run " + action, Number: 3, Conclusion: "skipped"}
			j.Steps = append(j.Steps[:1], model.Step{Name: "other", Number: 2, Start: mainStart, End: end, Conclusion: "cancelled"}, j.Steps[1])
			j.Events = j.Events[:1]
		default:
			st := model.Step{Number: 3, Name: "other", Start: "2025-01-01T00:00:15Z", End: "2025-01-01T00:00:16Z", Conclusion: "cancelled"}
			if stage == "cleanup" {
				st.Name = "Post Run " + action
			}
			if stage == "timeout" {
				j.Conclusion = "timed_out"
				st.Conclusion = "timed_out"
			}
			j.Steps = append(j.Steps, st)
		}
		r := Analyze(s, p)
		if r.Affected || (r.Findings[0].ReportedExecution == "OBSERVED") != (stage == "cleanup" || stage == "timeout" || stage == "later") {
			t.Fatal(stage, r.Gaps)
		}
		if (stage == "setup" || stage == "before-start") && r.Decision != "ABSTAIN" {
			t.Fatal(stage)
		}
	}
}
