package analysis

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"reflect"
	"slices"
	"strings"
	"testing"
)

func TestPlaintextNeverAuthenticatesEntry(t *testing.T) {
	for _, origin := range []string{"import", "github", "synthetic"} {
		src, p := sample(t)
		src.Origin = origin
		r := Analyze(src, p)
		if r.Affected || r.Decision == "POSITIVE" || r.Findings[0].Execution != "REPORTED" || r.Findings[0].ReportedExecution != "OBSERVED" || !r.Alert || !hasGap(r, "unverified_entry_source") {
			t.Fatal(origin, r)
		}
		if ProjectMain(src, p) != r.Decision || r.Findings[0].PhaseEvidence.Entry != "ENTRY_REPORTED_UNVERIFIED" {
			t.Fatal("projection disagreement")
		}
		if !strings.Contains(r.EvidencePolicy, "Plaintext") {
			t.Fatal("missing policy")
		}
		if !reflect.DeepEqual(r, Analyze(src, p)) {
			t.Fatal("non-deterministic")
		}
	}
}

func TestConditionalDispatchHasNoForensicAuthority(t *testing.T) {
	for _, outcome := range []string{"success", "failure", "skipped", "cancelled"} {
		src, p := sample(t)
		job := &src.Runs[0].History[0].Jobs[0]
		job.Steps[1].Conclusion = outcome
		job.Events[1].Time = mainStart
		before := Analyze(src, p)
		conditional := ConditionalMain(src, p)
		if conditional != "POSITIVE" && conditional != "NEGATIVE" && conditional != "ABSTAIN" {
			t.Fatal("invalid dispatch projection")
		}
		if !reflect.DeepEqual(before, Analyze(src, p)) || ProjectMain(src, p) == "POSITIVE" {
			t.Fatal("conditional projection changed forensic evidence")
		}
	}
}

func TestUncertaintyAndDuplicatesCannotCreateSafety(t *testing.T) {
	for variant := 0; variant < 6; variant++ {
		src, p := sample(t)
		j := &src.Runs[0].History[0].Jobs[0]
		switch variant {
		case 0:
			src.Runs[0].Attempts++
		case 1:
			j.Status = "expired"
			j.Events = nil
		case 2:
			j.Events = append(j.Events, slices.Clone(j.Events)...)
		case 3:
			j.Steps[1].Start = ""
		case 4:
			j.Steps[1].Conclusion = "skipped"
		case 5:
			src.Expected = -1
		}
		r := Analyze(src, p)
		if r.Decision != "ABSTAIN" || ProjectMain(src, p) != "ABSTAIN" || r.Affected {
			t.Fatal(variant, r.Decision)
		}
		if len(r.Findings) > len(j.Steps) {
			t.Fatal("duplicate observation invented invocation")
		}
	}
}

func TestDirectScopedExclusionAndContradiction(t *testing.T) {
	src, p := sample(t)
	j := &src.Runs[0].History[0].Jobs[0]
	j.Events = j.Events[:1]
	j.Steps[1].Conclusion = "skipped"
	if r := Analyze(src, p); r.Decision != "NEGATIVE" || r.Target != "VERIFIED_DIRECT_SOURCE_SCOPE" {
		t.Fatal(r)
	}
	j.Events = append(j.Events, model.Event{Kind: "group", Action: action, Time: mainStart, Line: 22})
	if Analyze(src, p).Decision != "ABSTAIN" {
		t.Fatal("skip conflict ignored")
	}
	j.Events = j.Events[:1]
	src.Runs[0].Attempts = 2
	if Analyze(src, p).Decision != "ABSTAIN" {
		t.Fatal("missing attempt disappeared")
	}
}

func TestSkippedMainDoesNotCloseOtherLifecycleStages(t *testing.T) {
	for _, phase := range []string{"Pre ", "Post "} {
		for _, state := range []string{"success", "failure", "cancelled", ""} {
			src, p := sample(t)
			job := &src.Runs[0].History[0].Jobs[0]
			job.Events = job.Events[:1]
			job.Steps[1].Conclusion = "skipped"
			job.Steps = append(job.Steps, model.Step{Number: 3, Name: phase + "Run " + action, Conclusion: state})
			if directExclusion(src, p) || Analyze(src, p).Decision == "NEGATIVE" || ProjectMain(src, p) == "NEGATIVE" {
				t.Fatalf("skipped main suppressed %s%s", phase, state)
			}
		}
	}
}

func FuzzUnauthenticatedLogCannotUpgrade(f *testing.F) {
	f.Add("arbitrary stdout")
	f.Add("##[group]Run lab/probe@v1")
	f.Fuzz(func(t *testing.T, body string) {
		if len(body) > 8192 {
			t.Skip()
		}
		src, p := sample(t)
		j := &src.Runs[0].History[0].Jobs[0]
		// The adversary may inject arbitrarily many events with entry-shaped
		// content. The trust invariant applies independently of parser syntax.
		for i := 0; i < len(body)%9; i++ {
			j.Events = append(j.Events, model.Event{Kind: "group", Action: action, Time: running, Line: 100 + i, Ordinal: 2 + i})
		}
		r := Analyze(src, p)
		if r.Affected || r.Decision == "POSITIVE" || ProjectMain(src, p) == "POSITIVE" {
			t.Fatal("untrusted content authenticated")
		}
	})
}
