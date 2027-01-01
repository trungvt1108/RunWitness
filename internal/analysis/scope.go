package analysis

import (
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/model"
	"slices"
	"strings"
)

// JobScope deliberately separates a terminal scheduler outcome from preserved
// handler observations and the viability of a scoped negative decision.
type JobScope struct {
	Local     []string `json:"local_gap_ids"`
	Inherited []string `json:"inherited_gap_ids"`
	Context   []string `json:"context_gap_ids"`
	Blocking  []string `json:"blocking_gap_ids"`
	Position
	Label        string   `json:"name"`
	Outcome      string   `json:"conclusion"`
	Progress     string   `json:"progress"`
	Cause        string   `json:"cause"`
	Relevance    string   `json:"relevance"`
	Availability string   `json:"log_availability"`
	Timeline     string   `json:"step_evidence"`
	Attribution  string   `json:"target_attribution"`
	Scope        string   `json:"scope"`
	Uncertainty  []string `json:"uncertainty"`
}

func timedOut(s string) bool { return s == "cancelled" || s == "timed_out" || s == "canceled" }
func terminal(j model.Job) bool {
	if j.StatusAPI != "" && j.StatusAPI != "completed" {
		return false
	}
	return slices.Contains([]string{"success", "skipped", "failure", "cancelled", "timed_out", "neutral", "canceled"}, j.Conclusion)
}
func coherent(j model.Job) bool {
	var last int
	prev := model.Time("")
	for _, s := range j.Steps {
		if s.Number <= last {
			return false
		}
		last = s.Number
		if s.Conclusion == "skipped" {
			continue
		}
		start, end := model.Time(s.Start), model.Time(s.End)
		if start.IsZero() || end.IsZero() || end.Before(start) || !prev.IsZero() && start.Before(prev) {
			return false
		}
		prev = end
	}
	return true
}

// The inventory is closed only for projected calls in this completed job.
// Missing cleanup cannot establish non-execution of a scheduled invocation.
func accounted(j model.Job) bool {
	if !terminal(j) {
		return false
	}
	if !timedOut(j.Conclusion) {
		return true
	}
	if j.Status != "ok" || len(j.Steps) == 0 || !coherent(j) || j.Steps[0].Conclusion != "success" {
		return false
	}
	seenCancel := false
	for i, st := range j.Steps {
		if st.Number != i+1 || !slices.Contains([]string{"success", "failure", "skipped", "cancelled", "canceled", "timed_out", "neutral"}, st.Conclusion) {
			return false
		}
		if timedOut(st.Conclusion) {
			seenCancel = true
		}
	}
	return seenCancel
}

func uniqueLabels(uses []model.Use, action string, steps []model.Step) bool {
	expected := map[string]int{}
	for _, u := range uses {
		label := u.Name
		if label == "" {
			label = "Run " + u.Action
		}
		if u.Action == action {
			expected[label]++
		}
	}
	for _, u := range uses {
		if u.Action == action {
			continue
		}
		label := u.Name
		if label == "" {
			label = "Run " + u.Action
		}
		if expected[label] > 0 {
			return false
		}
	}
	for _, st := range steps {
		if stage, ok := matches(st, action, uses); ok && stage == "main" {
			expected[st.Name]--
			if expected[st.Name] < 0 {
				return false
			}
		}
	}
	return true
}

func explainInvocation(f *Finding, j model.Job, st model.Step, prepared, declared bool) {
	f.StepStatus = st.Conclusion
	f.JobStatus = j.Conclusion
	f.Reasoning = []string{}
	f.Alternatives = []string{"A tag today cannot resolve a historical invocation.", "Setup alone cannot prove handler entry."}
	if declared {
		f.Reasoning = append(f.Reasoning, "Historical workflow binds the component and reference to this job.")
	}
	if f.SHA != "" {
		f.Reasoning = append(f.Reasoning, "Timed setup metadata binds the historical SHA to this attempt and job.")
	}
	if prepared {
		f.Reasoning = append(f.Reasoning, "Successful setup supports preparation. A cache may have supplied the files.")
	}
	f.InvocationScope = "OPEN"
	switch f.Execution {
	case "REPORTED":
		f.Reasoning = append(f.Reasoning, "The source reports an entry-shaped boundary. An ordinary command can emit the same bytes.")
		f.Alternatives = append(f.Alternatives, "The reported entry may have been printed by another invocation.")
		f.Next = "Obtain an independently authenticated, attempt-bound entry receipt before asserting execution."
	case "OBSERVED":
		f.Reasoning = append(f.Reasoning, "One timed group agrees with the declared action, label and step outcome.")
		f.Alternatives = append(f.Alternatives, "A skipped step is inconsistent with this observed boundary.")
		if f.SHA != "" && prepared && j.Status == "ok" {
			f.InvocationScope = "SUPPORTED"
		}
	case "SKIPPED":
		f.InvocationScope = "SKIPPED"
		f.Reasoning = append(f.Reasoning, "The API explicitly reports skip. Review the other lifecycle stages independently.")
	case "CONFLICTING":
		f.InvocationScope = "CONFLICTING"
		f.Next = "Compare the opposing observations with independently retained runner records."
	default:
		f.Next = "Obtain the exact attempt's step metadata and untruncated job log before attributing execution."
	}
	if j.Status != "ok" {
		f.Next = "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
	}
	if timedOut(j.Conclusion) {
		f.Limitation += " Cancellation leaves later cleanup and effects uncertain."
	}
	if f.Stage == "pre" {
		f.Limitation += " A pre-stage observation alone cannot establish main-stage entry."
	}
}

func (r *Report) assessJob(pos Position, j model.Job, first, before int) {
	pos.Job = j.ID
	scope := JobScope{Position: pos, Label: j.Name, Outcome: j.Conclusion, Progress: "TERMINAL", Cause: "UNKNOWN", Availability: j.Status, Timeline: "ORDERED", Scope: "ACCOUNTED", Relevance: "NO_DIRECT_CANDIDATE", Attribution: "NOT_APPLICABLE"}
	if j.Conclusion == "cancelled" && j.CancelSource != "" {
		switch j.CancelSource {
		case "fail_fast", "concurrency", "workflow", "operator":
			scope.Cause = j.CancelSource
		}
	}
	if !terminal(j) {
		scope.Progress = "UNFINISHED"
	}
	if !coherent(j) || len(j.Steps) == 0 {
		scope.Timeline = "INDETERMINATE"
	}
	fs := r.Findings[first:]
	if len(fs) > 0 {
		scope.Relevance = "DIRECT_OR_POTENTIAL"
		scope.Attribution = "ACCOUNTED"
	}
	for _, f := range fs {
		if f.InvocationScope == "OPEN" || f.InvocationScope == "CONFLICTING" {
			scope.Attribution = "UNRESOLVED"
		}
	}
	if timedOut(j.Conclusion) {
		scope.Progress = "CANCELLATION_UNLOCATED"
		if j.Conclusion == "timed_out" {
			scope.Cause = "TIMEOUT"
		}
		for _, step := range j.Steps {
			if !timedOut(step.Conclusion) {
				continue
			}
			scope.Progress = "OTHER_STEP"
			if step.Number == 1 {
				scope.Progress = "DURING_SETUP"
			}
			if strings.HasPrefix(step.Name, "Post ") {
				scope.Progress = "DURING_CLEANUP"
			}
			for _, f := range fs {
				if f.Step == step.Number {
					scope.Progress = "TARGET_BOUNDARY_UNKNOWN"
					if f.Execution == "OBSERVED" {
						scope.Progress = "DURING_" + strings.ToUpper(f.Stage)
					}
					break
				}
				if f.Step > 0 && f.Step < step.Number && f.Execution == "OBSERVED" {
					scope.Progress = "AFTER_OBSERVED_ENTRY"
				}
				if f.Step > step.Number && f.Execution == "SKIPPED" {
					scope.Progress = "BEFORE_SKIPPED_TARGET"
				}
			}
			if strings.HasPrefix(step.Name, "Post ") {
				scope.Progress = "DURING_CLEANUP"
			}
			break
		}
	}
	for _, g := range r.Gaps[before:] {
		scope.Uncertainty = append(scope.Uncertainty, g.Kind)
	}
	if len(scope.Uncertainty) > 0 {
		scope.Scope = "PARTIAL"
		if len(fs) == 0 {
			scope.Relevance = "UNRESOLVED"
		}
	}
	r.Jobs = append(r.Jobs, scope)
	r.count("terminal_jobs", one(terminal(j)), 1, false)
	r.count("job_evidence", one(scope.Scope == "ACCOUNTED"), 1, false)
}
func (r *Report) finish(s model.Source) {
	r.Boundaries = []string{"Completeness describes visible inventory and reported invocations only. Lifecycle hooks without metadata, indirect actions and missing runner output can remain invisible."}
	// Positive witnesses survive uncertainty elsewhere. Negative decisions
	// require the original complete, gap-free observation rule.
	r.Target = "ACCOUNTED"
	r.Decision = "ABSTAIN"
	if len(r.Gaps) > 0 {
		r.Target = "UNRESOLVED"
	}
	if r.Affected {
		r.Decision = "POSITIVE"
	} else if len(r.Gaps) == 0 {
		r.Decision = "NEGATIVE"
		for _, f := range r.Findings {
			if !slices.Contains([]string{"NO_MATCH_OBSERVED", "SKIPPED_ACTION"}, f.Verdict) {
				r.Decision = "ABSTAIN"
				break
			}
		}
	}
	if len(r.Findings) == 0 && !r.Affected && len(r.Gaps) == 0 {
		r.Decision = "ABSTAIN"
		r.Target = "NO_IDENTIFIED_INVOCATION"
	}
	if r.Decision == "ABSTAIN" && r.Target == "ACCOUNTED" {
		r.Target = "UNRESOLVED"
	}
	if s.Scope != nil {
		r.Boundaries = append(r.Boundaries, fmt.Sprintf("Only records visible to this identity, max %d runs. Attempt filter %s. Inventory cannot prove absence of deleted records.", s.Scope.Limit, s.Scope.Filter))
	}
	if len(r.Gaps) > 0 && !r.Affected && len(r.Findings) > 0 {
		closed := true
		for _, f := range r.Findings {
			if f.InvocationScope != "SUPPORTED" && f.InvocationScope != "SKIPPED" {
				closed = false
			}
		}
		if closed {
			r.Target = "OBSERVED_INVOCATIONS_ACCOUNTED_WITH_GAPS"
		}
	}
	if len(r.Gaps) > 0 && r.Affected {
		r.Target = "POSITIVE_WITH_GAPS"
	}
	if r.Completeness == "CONFLICTING" {
		r.Target = "CONFLICTING"
	}
	for _, key := range []string{"terminal_jobs", "job_evidence"} {
		if r.Coverage["jobs"].Status != "ACCOUNTED" || r.Coverage["attempts"].Status != "ACCOUNTED" {
			r.count(key, 0, 0, true)
		}
	}

}

// GitHub rounds API boundaries to seconds. Use ordinal corroboration only
// for a closed, ordered sequence with exactly one Run group per active
// handler or shell step. Unmatched starts disable this tie breaker.
func sequence(j model.Job) []model.Step {
	if j.Groups == 0 || len(j.Steps) < 2 || !coherent(j) || j.Steps[0].Name != "Set up job" || j.Steps[0].Conclusion != "success" {
		return nil
	}
	var ordered []model.Step
	for _, st := range j.Steps[1:] {
		if st.Conclusion == "skipped" || strings.HasPrefix(st.Name, "Post ") || st.Name == "Complete job" {
			continue
		}
		ordered = append(ordered, st)
	}
	if len(ordered) != j.Groups {
		return nil
	}
	previous := 0
	for _, e := range j.Events {
		if e.Kind == "resolve" {
			if previous != 0 || !timed(j.Steps[0], e.Time) {
				return nil
			}
			continue
		}
		if e.Ordinal <= previous || e.Ordinal > len(ordered) || !timed(ordered[e.Ordinal-1], e.Time) {
			return nil
		}
		previous = e.Ordinal
	}
	return ordered
}
