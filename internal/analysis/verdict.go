package analysis

import (
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"slices"
	"strings"
)

// ProjectMain evaluates a closed, service-step model for offline research.
// Its assumptions are stronger than the public log-witness contract.
func ProjectMain(src model.Source, p incidents.Pack) string {
	// The same evidence policy governs forensic main and invocation claims.
	// A non-main observation cannot establish main entry.
	report := Analyze(src, p)
	if report.Decision == "NEGATIVE" {
		return "NEGATIVE"
	}
	return "ABSTAIN"
}

// ConditionalMain reports a hypothetical dispatch interpretation. This value
// never supplies evidence to Analyze or ProjectMain.
func ConditionalMain(src model.Source, p incidents.Pack) string {
	unknown := src.Expected < 0 || len(src.Runs) != src.Expected || len(src.Runs) == 0 || p.Confidence != "verified"
	for _, i := range src.Issues {
		if !i.Recovered && !strings.Contains(i.Kind, "archive") {
			unknown = true
		}
	}
	for _, run := range src.Runs {
		if len(run.History) != run.Attempts || len(run.History) == 0 {
			unknown = true
		}
		for _, a := range run.History {
			if a.InWindow == "AFTER" || a.InWindow == "BEFORE" {
				continue
			}
			config := run.Config
			if a.Workflow != nil && a.Revision != "" && a.Revision == run.Head {
				config = *a.Workflow
			}
			if a.Expected != len(a.Jobs) || a.InWindow == "UNKNOWN" {
				unknown = true
			}
			if (config.Status == "unsupported_workflow" || config.Status == "reusable_call") && projectedBridge(src, run, 0) {
				config.Status = "ok"
				if a.Expected == 0 && len(a.Jobs) == 0 && !slices.ContainsFunc(config.Jobs, func(d model.Definition) bool { return d.Calls == "" }) {
					continue
				}
			}
			if config.Status != "ok" || len(a.Jobs) == 0 {
				unknown = true
				continue
			}
			for _, j := range a.Jobs {
				if carried(a, j) {
					unknown = true
					continue
				}
				if j.Conclusion == "skipped" && !schedulesConflict(j) {
					continue
				}
				var options []model.Definition
				for _, d := range config.Jobs {
					label := d.Name
					if label == "" {
						label = d.Key
					}
					if d.Calls == "" && label != "" && label != "[redacted]" && (j.Name == label || strings.HasPrefix(j.Name, label+" (") && strings.HasSuffix(j.Name, ")")) {
						options = append(options, d)
					}
				}
				if len(options) != 1 || !terminal(j) || schedulesConflict(j) {
					unknown = true
					continue
				}
				match, open := directMain(j, options[0], p)
				if match {
					return "POSITIVE"
				}
				if open {
					unknown = true
				}
			}
		}
	}
	if !unknown {
		return "NEGATIVE"
	}
	return "ABSTAIN"
}

func carried(a model.Attempt, j model.Job) bool {
	return a.Number > 1 && interval(j.End).before(interval(a.Started))
}

// directMain is a step-level inference. It assumes a closed declaration
// inventory and genuine API results, not a particular runner log wording.
func directMain(j model.Job, def model.Definition, p incidents.Pack) (positive, uncertain bool) {
	if len(def.Uses) == 0 || len(def.Uses) > 128 || def.Calls != "" || len(j.Steps) == 0 || len(j.Steps) > 512 {
		return false, true
	}
	setup := j.Steps[0]
	if setup.Number != 1 || setup.Name != "Set up job" || setup.Conclusion != "success" || j.StatusAPI != "" && j.StatusAPI != "completed" {
		return false, true
	}
	if j.Status != "ok" && len(j.Events) != 0 {
		return false, true
	}
	if j.Status != "ok" && j.Status != "missing" && j.Status != "denied" && j.Status != "expired" && j.Status != "unavailable" && j.Status != "unknown" {
		return false, true
	}
	names := map[string]bool{}
	actions := map[string]bool{}
	for _, u := range def.Uses {
		label := mainLabel(u)
		if label == "[redacted]" || strings.HasPrefix(label, "Post ") || strings.HasPrefix(label, "Pre ") || label == setup.Name || label == "Complete job" {
			return false, true
		}
		names[label] = true
		actions[u.Action] = true
	}
	var steps []model.Step
	prev := 0
	var last stamp
	for _, st := range j.Steps {
		if st.Number <= prev {
			return false, true
		}
		prev = st.Number
		if st.Conclusion != "skipped" {
			low, high := interval(st.Start), interval(st.End)
			if high.before(low) || high.before(last) || low.before(last) || interval(j.End).before(low) || high.before(interval(j.Start)) {
				return false, true
			}
			if !high.lo.IsZero() {
				last = high
			}
		}
		if names[st.Name] {
			steps = append(steps, st)
		}
	}
	var groups []model.Event
	resolved := map[string][]string{}
	for _, ev := range j.Events {
		if ev.Kind == "group" {
			if !actions[ev.Action] {
				return false, true
			}
			groups = append(groups, ev)
		} else if ev.Kind == "resolve" && (timed(setup, ev.Time) || setup.Start == "" && setup.End == "" && ev.Time != "" && ev.Ordinal == 0 && model.Time(ev.Time).Equal(model.Time(j.Start))) {
			resolved[ev.Action] = append(resolved[ev.Action], ev.SHA)
		}
	}
	if len(groups) > len(def.Uses) || len(steps) > len(def.Uses) {
		return false, true
	}
	// Align two partial, ordered channels to the immutable declaration
	// sequence. Merge hypotheses at the same offsets instead of guessing a
	// unique invocation. A corrupt or excessive search remains open.
	type cursor struct{ row, group int }
	states := map[cursor]int{{}: excluded}
	budget := 100000
	for _, u := range def.Uses {
		next := map[cursor]int{}
		for pos, mask := range states {
			budget--
			if budget < 0 {
				return false, true
			}
			for take := 0; take <= 1; take++ {
				var st model.Step
				if take == 1 {
					if pos.row >= len(steps) || steps[pos.row].Name != mainLabel(u) {
						continue
					}
					st = steps[pos.row]
				}
				for keep := 0; keep <= 1; keep++ {
					var group model.Event
					if keep == 1 {
						if pos.group >= len(groups) || groups[pos.group].Action != u.Action || st.Conclusion == "skipped" {
							continue
						}
						group = groups[pos.group]
						if st.Start != "" && !model.Time(st.Start).Equal(model.Time(group.Time)) {
							continue
						}
					}
					status := mainState(j, u, st, group, resolved, p)
					key := cursor{pos.row + take, pos.group + keep}
					next[key] |= combine(mask, status)
				}
			}
		}
		states = next
	}
	outcomes := states[cursor{len(steps), len(groups)}]
	return outcomes == entered, outcomes != entered && outcomes != excluded
}

const (
	excluded = 1 << iota
	possible
	entered
)

func combine(mask, status int) int {
	if status == entered {
		return entered
	}
	if status == possible {
		if mask&(excluded|possible) != 0 {
			return possible | mask&entered
		}
	}
	return mask
}

func mainLabel(u model.Use) string {
	if u.Name != "" {
		return u.Name
	}
	return "Run " + u.Action
}

func mainState(j model.Job, u model.Use, st model.Step, group model.Event, resolved map[string][]string, p incidents.Pack) int {
	path, ref, _ := strings.Cut(u.Action, "@")
	comp, ok := p.Lookup(u.Action)
	if !ok || strings.Join(strings.Split(path, "/")[2:], "/") != comp.Path || st.Conclusion == "skipped" {
		return excluded
	}
	versions := resolved[u.Action]
	root := strings.Join(strings.Split(path, "/")[:2], "/") + "@" + ref
	if root != u.Action {
		versions = append(slices.Clone(versions), resolved[root]...)
	}
	if model.SHA.MatchString(ref) {
		versions = append(slices.Clone(versions), strings.ToLower(ref))
	}
	bad, clean := false, false
	for _, sha := range versions {
		if slices.Contains(comp.SHAs, sha) {
			bad = true
		} else {
			clean = true
		}
	}
	if clean && !bad {
		return excluded
	}
	begin, end := interval(j.Start), interval(j.End)
	instant := st.Start
	if instant == "" {
		instant = group.Time
	}
	if instant != "" {
		begin = interval(instant)
		end = begin
	}
	if end.before(interval(p.Start)) || interval(p.End).before(begin) {
		return excluded
	}
	if !bad || clean || st.Number <= 1 || st.Conclusion != "success" && st.Conclusion != "failure" {
		return possible
	}
	if p.Start != "" && (begin.lo.IsZero() || begin.lo.Before(model.Time(p.Start))) || p.End != "" && (end.lo.IsZero() || end.lo.After(model.Time(p.End))) {
		return possible
	}
	return entered
}

// A zero-job call-only projection contributes no direct step. Require a
// unique separately inventoried child at the same path and revision on every
// edge. This says nothing about calls between unrelated hosted run IDs.
func projectedBridge(src model.Source, run model.Run, depth int) bool {
	if depth >= 4 || len(run.Config.Jobs) == 0 || len(run.Config.Jobs) > 32 || run.Config.Status != "unsupported_workflow" && run.Config.Status != "reusable_call" || !model.SHA.MatchString(run.Head) {
		return false
	}
	linked := false
	for _, job := range run.Config.Jobs {
		call := job.Calls
		if call == "" {
			if len(job.Uses) == 0 {
				return false
			}
			continue
		}
		if !strings.HasPrefix(call, "./.github/workflows/") || strings.ContainsAny(strings.TrimPrefix(call, "./.github/workflows/"), "/\\$%") {
			return false
		}
		var child *model.Run
		for k := range src.Runs {
			other := &src.Runs[k]
			if other.Workflow == call[2:] && other.Head == run.Head {
				if child != nil {
					return false
				}
				child = other
			}
		}
		if child == nil || child.ID == run.ID || child.Config.Digest == "" || child.Config.Status != "ok" && !projectedBridge(src, *child, depth+1) {
			return false
		}
		linked = true
	}
	return linked
}
