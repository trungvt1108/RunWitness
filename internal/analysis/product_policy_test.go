package analysis

import (
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/internal/model"
)

func TestDirectExclusionRequiresClosedHistoricalInventory(t *testing.T) {
	for _, tc := range []struct {
		name   string
		mutate func(*model.Source)
		closed bool
	}{
		{"closed skipped direct use", func(s *model.Source) {}, true},
		{"missing attempt", func(s *model.Source) { s.Runs[0].History = nil }, false},
		{"missing workflow", func(s *model.Source) { s.Runs[0].Config.Status = "missing_workflow" }, false},
		{"incomplete job census", func(s *model.Source) { s.Runs[0].History[0].Expected++ }, false},
		{"empty job census", func(s *model.Source) { s.Runs[0].History[0].Jobs = nil; s.Runs[0].History[0].Expected = 0 }, false},
		{"unrecovered inventory issue", func(s *model.Source) { s.Issues = []model.Issue{{Kind: "partial_pagination"}} }, false},
		{"recovered inventory issue", func(s *model.Source) { s.Issues = []model.Issue{{Kind: "partial_pagination", Recovered: true}} }, true},
		{"archive issue is separate", func(s *model.Source) { s.Issues = []model.Issue{{Kind: "archive_unavailable"}} }, true},
		{"skipped whole job", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Conclusion = "skipped"
			j.Steps = nil
			j.Events = nil
		}, true},
		{"missing log", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Status = "expired" }, false},
		{"setup did not finish", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Steps[0].Conclusion = "failure" }, false},
		{"discontinuous ordinal", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Steps[1].Number = 3 }, false},
		{"missing definition", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Name = "other" }, false},
		{"ambiguous definition", func(s *model.Source) { s.Runs[0].Config.Jobs = append(s.Runs[0].Config.Jobs, s.Runs[0].Config.Jobs[0]) }, false},
		{"nested call open", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Calls = "./.github/workflows/child.yml" }, false},
		{"no uses", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Uses = nil }, false},
		{"undeclared target event", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Events = append(j.Events, model.Event{Kind: "resolve", Action: "lab/probe@v2", SHA: sha})
		}, false},
		{"unrelated event", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Events = append(j.Events, model.Event{Kind: "group", Action: "lab/unrelated@v1"})
		}, true},
		{"ambiguous step labels", func(s *model.Source) { d := &s.Runs[0].Config.Jobs[0]; d.Uses = append(d.Uses, d.Uses[0]) }, false},
		{"missing main boundary", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Steps[1].Name = "shell work" }, false},
		{"fully skipped callbacks", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Steps = append(j.Steps, model.Step{Number: 3, Name: "Post Run " + action, Conclusion: "skipped"})
		}, true},
		{"relevant subpath unsupported", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Uses[0].Action = "lab/probe/subpath@v1" }, false},
		{"unrelated declared action", func(s *model.Source) {
			s.Runs[0].Config.Jobs[0].Uses[0].Action = "lab/unrelated@v1"
			s.Runs[0].History[0].Jobs[0].Events = nil
		}, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			j := &s.Runs[0].History[0].Jobs[0]
			j.Events = j.Events[:1]
			j.Steps[1].Conclusion = "skipped"
			tc.mutate(&s)
			if got := directExclusion(s, p); got != tc.closed {
				t.Fatalf("direct scope closed=%v, want %v", got, tc.closed)
			}
		})
	}
}

func TestHistoricalExclusionHonorsAttemptConfigAndPinnedResolution(t *testing.T) {
	s, p := sample(t)
	r := &s.Runs[0]
	r.Head = strings.Repeat("a", 40)
	a := &r.History[0]
	a.Revision = r.Head
	cfg := r.Config
	a.Workflow = &cfg
	r.Config.Status = "missing_workflow"
	benign := strings.Repeat("b", 40)
	use := "lab/probe@" + benign
	a.Workflow.Jobs[0].Uses[0].Action = use
	j := &a.Jobs[0]
	j.Steps[1].Name = "Run " + use
	j.Events = []model.Event{{Kind: "resolve", Action: use, SHA: benign}}
	if !directExclusion(s, p) {
		t.Fatal("closed immutable benign direct use did not exclude")
	}
	j.Events[0].SHA = sha
	if directExclusion(s, p) {
		t.Fatal("contradictory pinned resolution closed scope")
	}
}

func TestConditionalDispatchInventoryBranches(t *testing.T) {
	for _, tc := range []struct {
		name   string
		mutate func(*model.Source)
		want   string
	}{
		{"outside before", func(s *model.Source) { s.Runs[0].History[0].InWindow = "BEFORE" }, "NEGATIVE"},
		{"outside after", func(s *model.Source) { s.Runs[0].History[0].InWindow = "AFTER" }, "NEGATIVE"},
		{"missing config", func(s *model.Source) { s.Runs[0].Config.Status = "missing_workflow" }, "ABSTAIN"},
		{"missing jobs", func(s *model.Source) { s.Runs[0].History[0].Jobs = nil }, "ABSTAIN"},
		{"missing attempts", func(s *model.Source) { s.Runs[0].History = nil }, "ABSTAIN"},
		{"carried previous execution", func(s *model.Source) { a := &s.Runs[0].History[0]; a.Number = 2; a.Started = "2025-01-02T00:00:00Z" }, "ABSTAIN"},
		{"no unique definition", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Name = "other" }, "ABSTAIN"},
		{"skipped job", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Conclusion = "skipped"
			j.Steps = nil
			j.Events = nil
		}, "NEGATIVE"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			tc.mutate(&s)
			if got := ConditionalMain(s, p); got != tc.want {
				t.Fatal(got, tc.want)
			}
		})
	}
}

func TestOtherRepositoryExclusionRequiresIndependentResolution(t *testing.T) {
	for _, tc := range []struct {
		name   string
		mutate func(*model.Source)
		closed bool
	}{
		{"closed other direct repository", func(s *model.Source) {}, true},
		{"missing workflow", func(s *model.Source) { s.Runs[0].Config.Status = "unavailable" }, false},
		{"missing attempt", func(s *model.Source) { s.Runs[0].Attempts++ }, false},
		{"missing job inventory", func(s *model.Source) { s.Runs[0].History[0].Expected++ }, false},
		{"no jobs", func(s *model.Source) { a := &s.Runs[0].History[0]; a.Jobs = nil; a.Expected = 0 }, false},
		{"skipped job supplies no alternative", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Conclusion = "skipped" }, false},
		{"unavailable log", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Status = "expired" }, false},
		{"no matching declaration", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Name = "other" }, false},
		{"no declared alternatives", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Uses = nil }, false},
		{"target event", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Events[0].Action = action }, false},
		{"target declaration", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Uses[0].Action = action }, false},
		{"download outside setup", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Events[0].Time = running }, false},
		{"duplicated download", func(s *model.Source) { j := &s.Runs[0].History[0].Jobs[0]; j.Events = append(j.Events, j.Events[0]) }, false},
		{"no independent resolution", func(s *model.Source) { s.Runs[0].History[0].Jobs[0].Events = nil }, false},
		{"subpath is open", func(s *model.Source) {
			s.Runs[0].Config.Jobs[0].Uses[0].Action = "lab/alternative/sub@v1"
			s.Runs[0].History[0].Jobs[0].Events[0].Action = "lab/alternative/sub@v1"
		}, false},
		{"non-resolution is ignored", func(s *model.Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Events = append(j.Events, model.Event{Kind: "group", Action: "lab/alternative@v1", Ordinal: 1, Time: running})
		}, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			s.Runs[0].Config.Jobs[0].Uses[0].Action = "lab/alternative@v1"
			j := &s.Runs[0].History[0].Jobs[0]
			j.Events = j.Events[:1]
			j.Events[0].Action = "lab/alternative@v1"
			tc.mutate(&s)
			r := Report{Decision: "ABSTAIN"}
			r.limitDecision(s, p)
			if (r.Decision == "NEGATIVE") != tc.closed {
				t.Fatal(r.Decision, tc.closed)
			}
			if tc.closed && (r.Target != "OTHER_DIRECT_REPOSITORIES_ONLY" || len(r.Boundaries) != 1) {
				t.Fatal(r)
			}
		})
	}
}

func TestProjectedBridgeRequiresUniqueSameRevisionChildren(t *testing.T) {
	for _, tc := range []struct {
		name   string
		mutate func(*model.Source)
		want   bool
	}{
		{"same immutable child", func(s *model.Source) {}, true},
		{"missing child", func(s *model.Source) { s.Runs = s.Runs[:1] }, false},
		{"duplicate child", func(s *model.Source) { s.Runs = append(s.Runs, s.Runs[1]) }, false},
		{"different revision", func(s *model.Source) { s.Runs[1].Head = strings.Repeat("b", 40) }, false},
		{"same run cannot be its child", func(s *model.Source) { s.Runs[1].ID = s.Runs[0].ID }, false},
		{"missing retained workflow", func(s *model.Source) { s.Runs[1].Config.Digest = "" }, false},
		{"unsupported child", func(s *model.Source) { s.Runs[1].Config.Status = "missing_workflow" }, false},
		{"recursive child", func(s *model.Source) { s.Runs[1].Config = s.Runs[0].Config }, false},
		{"remote call", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Calls = "other/repo/.github/workflows/child.yml@main" }, false},
		{"unsafe local call", func(s *model.Source) { s.Runs[0].Config.Jobs[0].Calls = "./.github/workflows/../child.yml" }, false},
		{"no declared direct use", func(s *model.Source) {
			s.Runs[0].Config.Jobs = append(s.Runs[0].Config.Jobs, model.Definition{Key: "unknown"})
		}, false},
		{"additional declared direct use", func(s *model.Source) {
			s.Runs[0].Config.Jobs = append(s.Runs[0].Config.Jobs, model.Definition{Key: "direct", Uses: []model.Use{{Action: action}}})
		}, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s, p := sample(t)
			root := s.Runs[0]
			root.Head = strings.Repeat("a", 40)
			root.Config.Status = "reusable_call"
			root.Config.Jobs = []model.Definition{{Key: "call", Calls: "./.github/workflows/child.yml"}}
			root.History[0].Expected = 0
			root.History[0].Jobs = nil
			child := model.Run{ID: 20, Head: root.Head, Workflow: ".github/workflows/child.yml", Config: model.Config{Status: "ok", Digest: model.Digest([]byte("child"))}}
			s.Runs = []model.Run{root, child}
			tc.mutate(&s)
			if got := projectedBridge(s, s.Runs[0], 0); got != tc.want {
				t.Fatal(got, tc.want)
			}
			// Exercise the conditional inventory path without treating it as public evidence.
			got := ConditionalMain(s, p)
			if got != "ABSTAIN" && got != "NEGATIVE" {
				t.Fatal(got)
			}
		})
	}
	if projectedBridge(model.Source{}, model.Run{}, 4) {
		t.Fatal("depth bound ignored")
	}
}
