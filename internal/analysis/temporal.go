package analysis

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"strings"
	"time"
)

// stamp is a half-open source precision bucket. In particular .000 and an
// integer second denote different granularities even at the same instant.
type stamp struct{ lo, hi time.Time }

func interval(raw string) stamp {
	lo, err := time.Parse(time.RFC3339Nano, raw)
	if err != nil || len(raw) < 20 || raw[19] == ',' {
		return stamp{}
	}
	width := time.Second
	if raw[19] == '.' {
		for i := 20; i < len(raw) && raw[i] >= '0' && raw[i] <= '9'; i++ {
			if i >= 29 {
				return stamp{}
			}
			width /= 10
		}
	}
	return stamp{lo, lo.Add(width)}
}

func (a stamp) before(b stamp) bool {
	return !a.lo.IsZero() && !b.lo.IsZero() && !a.hi.After(b.lo)
}

func overlaps(st model.Step, ts string) bool {
	begin, end, event := interval(st.Start), interval(st.End), interval(ts)
	return !begin.lo.IsZero() && !end.lo.IsZero() && !event.lo.IsZero() && !end.before(begin) && !event.before(begin) && !end.before(event)
}

// Require an independent stage or step witness in shared time buckets.
// A Run-group counter is a log observation and can be influenced by tools.
func selectBoundary(bound []model.Step, candidate model.Step, j model.Job) bool {
	if candidate.Number == 0 {
		return false
	}
	for _, step := range bound {
		if step.Number == candidate.Number {
			continue
		}
		if step.Name == "Set up job" && candidate.Number > 1 {
			continue
		}
		if candidate.Number == 1 && step.Number > 1 {
			continue
		}
		if strings.HasPrefix(step.Name, "Post ") && !strings.HasPrefix(candidate.Name, "Post ") {
			continue
		}
		// On hosted runners several entire steps can complete in a single
		// bucket. A closed ordinal ledger can then corroborate a stage.
		a, b := model.Time(step.Start).Equal(model.Time(step.End)), model.Time(candidate.Start).Equal(model.Time(candidate.End))
		if !a && !b || step.Start == "" || candidate.Start == "" {
			return false
		}
	}
	return len(j.Steps) > 1
}

func repeatedDisplay(uses []model.Use, action string) bool {
	labels := map[string]bool{}
	for _, u := range uses {
		if u.Action != action || u.Name == "" {
			continue
		}
		if labels[u.Name] {
			return true
		}
		labels[u.Name] = true
	}
	return false
}

func ambiguousLifecycle(j model.Job, labels []model.Use, action string) bool {
	for _, st := range j.Steps {
		if st.Conclusion == "skipped" {
			continue
		}
		stage, ok := matches(st, action, labels)
		if ok && stage != "main" && (model.Time(st.Start).IsZero() || model.Time(st.End).IsZero()) {
			return true
		}
	}
	return false
}

func schedulesConflict(j model.Job) bool {
	if j.Conclusion != "skipped" {
		return false
	}
	for _, st := range j.Steps {
		if st.Conclusion != "" && st.Conclusion != "skipped" {
			return true
		}
	}
	return len(j.Events) > 0
}
