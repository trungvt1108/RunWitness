package analysis

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"testing"
)

func TestMissingServiceOrdinalBlocksExclusion(t *testing.T) {
	src, p := sample(t)
	j := &src.Runs[0].History[0].Jobs[0]
	j.Events = nil
	j.Steps[1].Conclusion = "skipped"
	j.Steps[1].Number = 3
	r := Analyze(src, p)
	if r.Decision != "ABSTAIN" || !hasGap(r, "missing_step_ordinal") {
		t.Fatal("hidden lifecycle row excluded")
	}
	j.Steps[1].Number = 2
	j.Steps = append(j.Steps, model.Step{Number: 3, Name: "Complete job", Conclusion: "success", Start: "2025-01-01T00:00:14Z", End: "2025-01-01T00:00:15Z"})
	if Analyze(src, p).Decision != "NEGATIVE" {
		t.Fatal("closed explicit skip lost")
	}
}
