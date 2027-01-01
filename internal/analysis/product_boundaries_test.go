package analysis

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"strings"
	"testing"
)

func TestLeadSharedClockKeepsCandidateWithoutInventedStep(t *testing.T) {
	s, p := sample(t)
	j := &s.Runs[0].History[0].Jobs[0]
	j.Steps[1].Start = end
	j.Steps[1].End = end
	j.Steps = append(j.Steps, model.Step{Number: 3, Name: "Complete job", Conclusion: "success", Start: end, End: end})
	j.Log = setup + " Download action repository '" + action + "' (SHA:" + sha + ")\n" + end + " ##[group]Run " + action + "\n"
	parser.NormalizeJob(j)
	r := Analyze(s, p)
	if len(r.Leads) != 1 || r.Leads[0].Priority != "POTENTIAL_EXPOSURE" || r.Leads[0].Step != 0 || r.Leads[0].Stage != "unknown" || r.Leads[0].SHA != sha {
		t.Fatalf("shared clock: %+v", r.Leads)
	}
	if r.Decision != "ABSTAIN" || r.Affected {
		t.Fatal("plaintext authenticated")
	}
}

func TestConditionalDispatchRejectsMalformedServiceLedger(t *testing.T) {
	for _, tc := range []struct {
		name string
		edit func(*model.Job, *model.Definition)
	}{
		{"empty declaration", func(j *model.Job, d *model.Definition) { d.Uses = nil }},
		{"nested call", func(j *model.Job, d *model.Definition) { d.Calls = "child" }},
		{"unfinished API", func(j *model.Job, d *model.Definition) { j.StatusAPI = "in_progress" }},
		{"unsupported availability", func(j *model.Job, d *model.Definition) { j.Status = "corrupt"; j.Events = nil }},
		{"unavailable yet events", func(j *model.Job, d *model.Definition) { j.Status = "missing" }},
		{"reserved setup label", func(j *model.Job, d *model.Definition) { d.Uses[0].Name = "Set up job" }},
		{"reserved cleanup label", func(j *model.Job, d *model.Definition) { d.Uses[0].Name = "Post helper" }},
		{"reserved complete label", func(j *model.Job, d *model.Definition) { d.Uses[0].Name = "Complete job" }},
		{"redacted label", func(j *model.Job, d *model.Definition) { d.Uses[0].Name = "[redacted]" }},
		{"duplicate ordinal", func(j *model.Job, d *model.Definition) { j.Steps[1].Number = 1 }},
		{"reversed interval", func(j *model.Job, d *model.Definition) { j.Steps[1].End = start }},
		{"foreign group", func(j *model.Job, d *model.Definition) { j.Events[1].Action = "other/action@v1" }},
		{"excess groups", func(j *model.Job, d *model.Definition) { j.Events = append(j.Events, j.Events[1]) }},
		{"excess matching rows", func(j *model.Job, d *model.Definition) {
			st := j.Steps[1]
			st.Number = 3
			st.Start = "2025-01-01T00:00:15Z"
			st.End = "2025-01-01T00:00:16Z"
			j.Steps = append(j.Steps, st)
		}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			j := &s.Runs[0].History[0].Jobs[0]
			d := &s.Runs[0].Config.Jobs[0]
			tc.edit(j, d)
			yes, open := directMain(*j, *d, p)
			if yes || !open {
				t.Fatal("malformed ledger closed", yes, open)
			}
		})
	}
}

func TestConditionalMainStateKeepsTrustAndWindowSeparate(t *testing.T) {
	for _, tc := range []struct {
		name                string
		ref, revision, when string
		want                int
	}{
		{"clean pin", strings.Repeat("b", 40), "", mainStart, excluded},
		{"matching pin", "1111111111111111111111111111111111111111", "", mainStart, entered},
		{"unresolved tag", "v1", "", mainStart, possible},
		{"contradictory pin", strings.Repeat("b", 40), sha, mainStart, possible},
		{"outside before", "v1", sha, "2024-01-01T00:00:10Z", excluded},
		{"outside after", "v1", sha, "2028-01-01T00:00:10Z", excluded},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			p.Start = start
			p.End = "2025-01-02T00:00:00Z"
			j := s.Runs[0].History[0].Jobs[0]
			u := model.Use{Action: "lab/probe@" + tc.ref}
			st := j.Steps[1]
			st.Start = tc.when
			resolved := map[string][]string{}
			if tc.revision != "" {
				resolved[u.Action] = []string{tc.revision}
			}
			if got := mainState(j, u, st, model.Event{}, resolved, p); got != tc.want {
				t.Fatal(got, tc.want)
			}
		})
	}
	s, p := sample(t)
	j := s.Runs[0].History[0].Jobs[0]
	u := model.Use{Action: action}
	st := j.Steps[1]
	st.Start = ""
	st.Conclusion = "failure"
	if mainState(j, u, st, model.Event{Time: mainStart}, map[string][]string{action: {sha}}, p) != entered {
		t.Fatal("group time not used")
	}
	u.Action = "lab/probe/sub@v1"
	p.Components[0].Path = "sub"
	if mainState(j, u, st, model.Event{Time: mainStart}, map[string][]string{action: {sha}}, p) != entered {
		t.Fatal("root resolution not joined")
	}
}

func TestSourceScopeAndLineageNeverEraseGaps(t *testing.T) {
	for _, window := range []string{"BEFORE", "AFTER", "UNKNOWN", "IN_SCOPE"} {
		s, p := sample(t)
		s.Scope = &model.InventoryScope{Filter: "attempt_started", CreatedFrom: start}
		s.Runs[0].History[0].InWindow = window
		r := Analyze(s, p)
		if !hasGap(r, "bounded_lookback") {
			t.Fatal("lookback forgotten")
		}
		if window == "UNKNOWN" && !hasGap(r, "unbounded_attempt") {
			t.Fatal("unbounded attempt lost")
		}
		if window == "BEFORE" || window == "AFTER" {
			if len(r.Leads) != 0 {
				t.Fatal("excluded attempt emitted lead")
			}
		}
	}
	s, p := sample(t)
	s.Runs[0].Head = strings.Repeat("a", 40)
	a := &s.Runs[0].History[0]
	cfg := s.Runs[0].Config
	a.Workflow = &cfg
	a.Revision = s.Runs[0].Head
	cfg.Jobs[0].Parent = "./.github/workflows/child.yml"
	cfg.Jobs[0].ChildDigest = strings.Repeat("b", 64)
	r := Analyze(s, p)
	if len(r.Leads) == 0 || len(r.Leads[0].Evidence) < 3 {
		t.Fatal("historical lineage lost")
	}
	s.Runs[0].History = append(s.Runs[0].History, *a)
	s.Runs[0].Attempts = 2
	if !hasGap(Analyze(s, p), "duplicate_attempt_job") {
		t.Fatal("duplicate job accepted")
	}
}

func TestSharedBoundaryAndLabelCounterexamples(t *testing.T) {
	s, _ := sample(t)
	j := s.Runs[0].History[0].Jobs[0]
	main := j.Steps[1]
	if selectBoundary(j.Steps, model.Step{}, j) {
		t.Fatal("zero ordinal")
	}
	if !selectBoundary(j.Steps, j.Steps[0], j) {
		t.Fatal("setup selection")
	}
	post := main
	post.Number = 3
	post.Name = "Post Run " + action
	if !selectBoundary([]model.Step{main, post}, main, j) {
		t.Fatal("post stole main")
	}
	if selectBoundary([]model.Step{main, {Number: 3, Start: mainStart, End: end}}, main, j) {
		t.Fatal("two timed live rows guessed")
	}
	uses := []model.Use{{Action: action, Name: "same"}, {Action: action, Name: "same"}}
	if !repeatedDisplay(uses, action) {
		t.Fatal("duplicate action labels")
	}
	if uniqueLabels([]model.Use{{Action: action}, {Action: "other/tool@v1", Name: "Run " + action}}, action, nil) {
		t.Fatal("foreign duplicate label")
	}
	if uniqueLabels([]model.Use{{Action: action}}, action, []model.Step{main, main}) {
		t.Fatal("duplicate matching service rows")
	}
	if terminal(model.Job{Conclusion: "success", StatusAPI: "in_progress"}) {
		t.Fatal("nonterminal service state")
	}
	if accounted(model.Job{Conclusion: "in_progress"}) {
		t.Fatal("unfinished accounted")
	}
	j.Conclusion = "cancelled"
	j.Steps[1].Conclusion = "mystery"
	if accounted(j) {
		t.Fatal("unknown cancellation outcome")
	}
}

func TestConditionalInventoryUsesPinnedAttemptAndUnrecoveredIssues(t *testing.T) {
	s, p := sample(t)
	s.Issues = []model.Issue{{Kind: "permission_denied", Locator: "runs"}}
	s.Runs[0].Head = strings.Repeat("a", 40)
	a := &s.Runs[0].History[0]
	cfg := s.Runs[0].Config
	a.Workflow = &cfg
	a.Revision = s.Runs[0].Head
	s.Runs[0].Config.Status = "missing_workflow"
	if got := ConditionalMain(s, p); got != "ABSTAIN" {
		t.Fatal("inventory issue disappeared", got)
	}
	j := model.Job{Conclusion: "skipped", Steps: []model.Step{{Number: 1, Conclusion: "success"}}}
	if !schedulesConflict(j) {
		t.Fatal("live step in skipped job")
	}
	if coherent(model.Job{Steps: []model.Step{{Number: 2, Conclusion: "skipped"}, {Number: 1, Conclusion: "skipped"}}}) {
		t.Fatal("reversed skipped ordinals")
	}
	s, p = sample(t)
	j = s.Runs[0].History[0].Jobs[0]
	j.Events = j.Events[:1]
	j.Steps[1].Conclusion = "skipped"
	s.Runs[0].History[0].Jobs[0] = j
	if ProjectMain(s, p) != "NEGATIVE" {
		t.Fatal("closed supplied skip did not project")
	}
}
