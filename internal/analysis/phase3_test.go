package analysis

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"testing"
)

func TestSourceBuckets(t *testing.T) {
	for _, tc := range []struct {
		a, b   string
		strict bool
	}{
		{"08.1Z", "08.199Z", false}, {"08Z", "08.999999999Z", false}, {"08.123456Z", "08.123457Z", true},
		{"08.123Z", "08.124Z", true}, {"08.999999999Z", "09Z", true}, {"08.123Z", "08.1230Z", false},
		{"08Z", "", false}, {"08.1234567891Z", "09Z", false},
	} {
		prefix := "2026-04-02T09:10:"
		if interval(prefix+tc.a).before(interval(prefix+tc.b)) != tc.strict {
			t.Errorf("pair %+v", tc)
		}
	}
	if !interval("2026-04-02T10:10:00+01:00").lo.Equal(interval("2026-04-02T09:10:00Z").lo) {
		t.Error("offset")
	}
	if interval("").before(interval(end)) || overlaps(model.Step{Start: start}, setup) {
		t.Error("missing bound")
	}
	if overlaps(model.Step{Start: end, End: setup}, end) {
		t.Error("reversed interval")
	}
}

func TestAttemptCarry(t *testing.T) {
	src, p := sample(t)
	run := &src.Runs[0]
	run.Attempts = 2
	a := run.History[0]
	a.Number = 2
	a.Jobs[0].End = end
	a.Started = "2025-01-02T01:00:00Z"
	run.History = []model.Attempt{a}
	r := Analyze(src, p)
	if len(r.Findings) != 0 || r.Affected || r.Decision != "ABSTAIN" || ProjectMain(src, p) != "ABSTAIN" || len(r.Jobs[0].Local) == 0 {
		t.Fatal("prior observation promoted")
	}
	a.Started = end
	if carried(a, a.Jobs[0]) {
		t.Error("equal clocks cannot establish carry")
	}
}

func TestGapPositionIsolation(t *testing.T) {
	src, _ := sample(t)
	r := Report{}
	r.gap(issuePosition("/actions/runs/71/attempts/2/logs"), "invalid_or_partial_archive", "/actions/runs/71/attempts/2/logs")
	r.gap(Position{Run: 71, Attempt: 2, Job: 4, Step: 8}, "ambiguous_boundary", "steps/8")
	for _, a := range []int{1, 2} {
		for _, id := range []int64{4, 5} {
			r.Jobs = append(r.Jobs, JobScope{Position: Position{Run: 71, Attempt: a, Job: id}})
		}
	}
	r.annotate(src)
	if len(r.Jobs[0].Inherited) != 0 || len(r.Jobs[2].Inherited) != 1 || len(r.Jobs[3].Local) != 0 || len(r.Jobs[2].Blocking) != 1 || r.Gaps[0].ID == r.Gaps[1].ID {
		t.Fatal("gap scope", r.Jobs)
	}
}

func TestInvocationConsensus(t *testing.T) {
	src, p := sample(t)
	d := src.Runs[0].Config.Jobs[0]
	j := src.Runs[0].History[0].Jobs[0]
	j.Events[1].Time = mainStart
	if yes, open := directMain(j, d, p); !yes || open {
		t.Fatal("service and action disagree", yes, open)
	}
	d.Uses = append(d.Uses, d.Uses[0])
	j.Events = j.Events[:1]
	if yes, open := directMain(j, d, p); !yes || open {
		t.Fatal("aggregate entry lost despite two feasible bindings")
	}
	j.Steps = append(j.Steps, model.Step{Number: 3, Name: j.Steps[1].Name, Conclusion: "skipped"})
	if yes, open := directMain(j, d, p); !yes || open {
		t.Fatal("unanimous entry lost")
	}
	j.Events = src.Runs[0].History[0].Jobs[0].Events
	j.Steps[1].Conclusion = "skipped"
	if yes, open := directMain(j, d, p); yes || !open {
		t.Fatal("contradicted skip")
	}
	j.Events = nil
	if yes, open := directMain(j, d, p); yes || open {
		t.Fatal("two explicit skips")
	}
}
