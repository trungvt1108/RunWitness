// Package analysis correlates projected facts. It never contacts GitHub.
package analysis

import (
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"slices"
	"strings"
)

type Position struct {
	Run     int64 `json:"run"`
	Attempt int   `json:"attempt"`
	Job     int64 `json:"job"`
	Step    int   `json:"step"`
}
type Evidence struct {
	Position
	ID          string `json:"id"`
	Type        string `json:"type"`
	Locator     string `json:"locator"`
	Time        string `json:"time,omitempty"`
	Observation string `json:"observation"`
	Digest      string `json:"digest"`
}
type Finding struct {
	SourceTrust       string     `json:"source_trust"`
	ReportedExecution string     `json:"reported_execution"`
	Assumptions       []string   `json:"unresolved_assumptions"`
	PhaseEvidence     StageFacts `json:"stage_evidence"`
	Reasoning         []string   `json:"reasoning"`
	Alternatives      []string   `json:"alternatives"`
	InvocationScope   string     `json:"invocation_completeness"`
	StepStatus        string     `json:"step_status"`
	JobStatus         string     `json:"job_status"`

	Position
	ID          string   `json:"id"`
	Rule        string   `json:"rule"`
	Action      string   `json:"action"`
	Stage       string   `json:"stage"`
	SHA         string   `json:"sha"`
	States      []string `json:"states"`
	Execution   string   `json:"execution"`
	Match       string   `json:"match"`
	Window      string   `json:"window"`
	Verdict     string   `json:"verdict"`
	Explanation string   `json:"explanation"`
	Evidence    []string `json:"evidence"`
	Missing     []string `json:"missing"`
	Counter     []string `json:"counter_evidence"`
	Limitation  string   `json:"limitation"`
	Next        string   `json:"next"`
}
type Gap struct {
	GapOwner
	Position
	Kind    string `json:"kind"`
	Locator string `json:"locator"`
}
type Metric struct {
	Observed int    `json:"observed"`
	Expected int    `json:"expected"`
	Status   string `json:"status"`
}
type Exposure struct {
	Run       int64        `json:"run"`
	Workflow  string       `json:"workflow"`
	Config    model.Config `json:"configured"`
	Effective string       `json:"effective_permissions"`
	Impact    string       `json:"impact"`
}
type Report struct {
	Leads             []Lead                `json:"leads"`
	TriageCounts      map[string]Metric     `json:"triage_counts"`
	TriageDefinitions map[string]string     `json:"triage_definitions"`
	EvidencePolicy    string                `json:"evidence_policy"`
	Histories         []ArchiveRecord       `json:"archive_receipts,omitempty"`
	Inventory         *model.InventoryScope `json:"inventory_scope,omitempty"`
	Jobs              []JobScope            `json:"jobs"`
	Target            string                `json:"target_completeness"`
	Decision          string                `json:"decision"`
	Boundaries        []string              `json:"scope_notes"`

	Version      string            `json:"version"`
	Tool         string            `json:"tool"`
	Repo         string            `json:"repo"`
	Origin       string            `json:"origin"`
	Incident     string            `json:"incident"`
	Collected    string            `json:"collected"`
	Since        string            `json:"since,omitempty"`
	Until        string            `json:"until,omitempty"`
	Completeness string            `json:"completeness"`
	Affected     bool              `json:"affected"`
	Alert        bool              `json:"alert"`
	Verdict      string            `json:"verdict"`
	Coverage     map[string]Metric `json:"coverage"`
	Findings     []Finding         `json:"findings"`
	Gaps         []Gap             `json:"gaps"`
	Exposure     []Exposure        `json:"exposure"`
	Evidence     []Evidence        `json:"evidence"`
	Requests     int               `json:"requests"`
	Limitations  string            `json:"limitations"`
}

func (r Report) Code() int {
	code := 0
	if r.Alert {
		code = 1
	}
	if r.Completeness != "COMPLETE_WITHIN_SCOPE" {
		code += 2
	}
	return code
}
func (r *Report) gap(pos Position, kind, loc string) {
	r.Gaps = append(r.Gaps, Gap{Position: pos, Kind: kind, Locator: loc})
}
func (r *Report) record(pos Position, kind, loc, ts, text, digest string) string {
	id := "E-" + model.Digest([]byte(r.Repo + "/" + loc + "/" + kind))[:20]
	r.Evidence = append(r.Evidence, Evidence{pos, id, kind, loc, ts, text, digest})
	return id
}
func (r *Report) count(key string, n, d int, unknown bool) {
	m := r.Coverage[key]
	m.Observed += n
	m.Expected += max(d, 0)
	if unknown || d < 0 || m.Status == "UNKNOWN" || m.Observed > m.Expected {
		m.Status = "UNKNOWN"
	} else if m.Expected == 0 {
		m.Status = "NOT_APPLICABLE"
	} else if m.Expected == m.Observed {
		m.Status = "ACCOUNTED"
	} else {
		m.Status = "PARTIAL"
	}
	r.Coverage[key] = m
}
func Analyze(s model.Source, p incidents.Pack) Report {
	r := Report{EvidencePolicy: "Direct source projection. API outcomes report service states. Plaintext and log digests cannot authenticate handler entry. No independent entry attestation is supplied.", Inventory: s.Scope, Version: "1", Tool: model.Version, Repo: s.Repo, Origin: s.Origin, Collected: s.Collected, Since: s.Since, Until: s.Until, Requests: s.Requests, Incident: p.ID, Completeness: "COMPLETE_WITHIN_SCOPE", Coverage: map[string]Metric{}, Findings: []Finding{}, Evidence: []Evidence{}, Gaps: []Gap{}, Limitations: "Runner-shaped lines are unauthenticated. Plaintext entry records are source reports. Independent handler entry remains unverified. Effective permissions, secret access and impact remain unknown. " + p.Limitations}
	unknown := s.Expected < 0 || s.Expected != len(s.Runs)
	if s.Scope != nil && s.Scope.Filter == "attempt_started" && s.Scope.CreatedFrom != "" && !slices.ContainsFunc(s.Issues, func(i model.Issue) bool { return i.Kind == "bounded_lookback" && !i.Recovered }) {
		r.gap(Position{}, "bounded_lookback", "runs")
		unknown = true
	}
	if unknown || len(s.Runs) == 0 {
		r.gap(Position{}, "missing_inventory", "runs")
	}
	if p.Confidence != "verified" {
		r.gap(Position{}, "incomplete_incident", "incident.json")
	}
	for _, i := range s.Issues {
		if !i.Recovered {
			r.gap(issuePosition(i.Locator), i.Kind, i.Locator)
			if i.Locator == "runs" || i.Locator == "repository" {
				unknown = true
			}
		}
	}
	r.count("inventory", len(s.Runs), s.Expected, s.Expected < 0 || unknown && len(s.Runs) == s.Expected)
	for _, k := range []string{"attempts", "jobs", "steps", "logs", "resolution", "attribution", "incident"} {
		r.count(k, 0, 0, unknown)
	}
	for _, run := range s.Runs {
		pos := Position{Run: run.ID}
		base := fmt.Sprintf("runs/%d", run.ID)
		r.Exposure = append(r.Exposure, Exposure{run.ID, run.Workflow, run.Config, "UNKNOWN", "UNKNOWN"})
		if run.Config.Status != "ok" && !slices.ContainsFunc(run.History, func(x model.Attempt) bool { return x.Workflow != nil && x.Revision == run.Head && x.Revision != "" }) {
			r.gap(pos, run.Config.Status, base+"/workflow")
			for _, key := range []string{"resolution", "attribution", "incident"} {
				r.count(key, 0, 0, true)
			}
		}
		rid := r.record(pos, "workflow", base+"/workflow", run.Created, run.Workflow+" "+run.Config.Status, run.Config.Digest)
		seen := map[int]bool{}
		for _, a := range run.History {
			seen[a.Number] = true
		}
		r.count("attempts", len(seen), run.Attempts, false)
		for n := 1; n <= run.Attempts; n++ {
			if !seen[n] {
				r.gap(Position{Run: run.ID, Attempt: n}, "missing_attempt", fmt.Sprintf("%s/attempts/%d", base, n))
				r.count("jobs", 0, 0, true)
			}
		}
		seenJobs := map[int64]bool{}
		for _, a := range run.History {
			pos.Attempt = a.Number
			loc := fmt.Sprintf("%s/attempts/%d", base, a.Number)
			if s.Scope != nil && s.Scope.Filter == "attempt_started" {
				r.record(pos, "attempt", loc, a.Started, a.InWindow+" "+a.Revision, "")
				if a.InWindow == "BEFORE" || a.InWindow == "AFTER" {
					r.count("excluded_attempts", 1, 1, false)
					continue
				}
				if a.InWindow != "IN_SCOPE" {
					r.gap(pos, "unbounded_attempt", loc)
				}
			}
			r.count("jobs", len(a.Jobs), a.Expected, len(a.Jobs) > a.Expected || a.Expected < 0)
			if a.Expected != len(a.Jobs) || len(a.Jobs) == 0 {
				r.gap(pos, "missing_jobs", loc)
			}
			for _, j := range a.Jobs {
				if seenJobs[j.ID] {
					r.gap(pos, "duplicate_attempt_job", loc)
					continue
				}
				seenJobs[j.ID] = true
				first := len(r.Findings)
				before := len(r.Gaps)
				effective := run
				declaration := rid
				if a.Workflow != nil && a.Revision == run.Head && run.Head != "" {
					effective.Config = *a.Workflow
					declaration = r.record(pos, "workflow", base+fmt.Sprintf("/attempts/%d/lineage/%d", a.Number, j.ID), a.Started, run.Workflow+" historical call at "+a.Revision, run.Config.Digest)
				} else if run.Config.Status != "ok" {
					r.gap(Position{Run: run.ID, Attempt: a.Number, Job: j.ID}, "unverified_call_graph", loc)
				}
				if carried(a, j) {
					r.gap(Position{Run: run.ID, Attempt: a.Number, Job: j.ID}, "job_precedes_attempt", loc+fmt.Sprintf("/jobs/%d", j.ID))
					r.record(Position{Run: run.ID, Attempt: a.Number, Job: j.ID}, "job", loc+fmt.Sprintf("/jobs/%d", j.ID), j.Start, "Inventory only: job ended before this attempt started", j.Digest)
					r.count("logs", 0, 1, false)
				} else {
					r.job(effective, a, j, declaration, p)
				}
				r.assessJob(pos, j, first, before)
			}
		}
	}
	if r.Coverage["jobs"].Status == "UNKNOWN" || r.Coverage["jobs"].Status == "PARTIAL" || r.Coverage["attempts"].Status == "PARTIAL" {
		for _, k := range []string{"steps", "logs", "resolution", "attribution", "incident"} {
			r.count(k, 0, 0, true)
		}
	}
	if len(r.Gaps) > 0 {
		r.Completeness = "PARTIAL"
		if len(s.Runs) == 0 {
			r.Completeness = "UNKNOWN"
		}
		for _, g := range r.Gaps {
			if g.Kind == "conflict" || g.Kind == "chronology_conflict" {
				r.Completeness = "CONFLICTING"
				break
			}
			if len(s.Runs) > 0 && (strings.HasPrefix(g.Kind, "missing_") || strings.HasSuffix(g.Kind, "_log") || g.Kind == "interrupted" || g.Kind == "parser_failure") {
				r.Completeness = "INCOMPLETE"
			}
		}
	}
	r.Verdict = "NO_MATCH_OBSERVED"
	if len(r.Gaps) > 0 {
		r.Verdict = "INCONCLUSIVE"
	}
	if r.Completeness == "CONFLICTING" {
		r.Verdict = "CONFLICTING_EVIDENCE"
	}
	if r.Alert {
		r.Verdict = "POTENTIAL_EXPOSURE"
	}
	if r.Affected {
		r.Verdict = "KNOWN_BAD_EXECUTION"
	}
	r.finish(s)
	r.annotate(s)
	r.limitDecision(s, p)
	if r.Completeness != "CONFLICTING" && directExclusion(s, p) {
		r.Decision = "NEGATIVE"
		r.Target = "VERIFIED_DIRECT_SOURCE_SCOPE"
		r.Boundaries = append(r.Boundaries, "Exclusion concerns only supplied direct declarations and service rows. It does not exclude transitive actions, hidden executions or upstream evidence fabrication.")
	} else if r.Decision == "NEGATIVE" {
		r.Decision = "ABSTAIN"
		r.Target = "UNRESOLVED"
	}
	r.buildTriage(s, p)
	return r
}
func one(b bool) int {
	if b {
		return 1
	}
	return 0
}
func (r *Report) job(run model.Run, a model.Attempt, j model.Job, rid string, p incidents.Pack) {
	pos := Position{Run: run.ID, Attempt: a.Number, Job: j.ID}
	loc := fmt.Sprintf("runs/%d/attempts/%d/jobs/%d", run.ID, a.Number, j.ID)
	jid := r.record(pos, "job", loc, j.Start, j.Name+" "+j.Conclusion+" log="+j.Status, j.Digest)
	skipped := j.Conclusion == "skipped"
	if !skipped {
		if len(j.Steps) > 0 && !coherent(j) {
			r.gap(pos, "inconsistent_step_timeline", loc)
		}
		if len(j.Steps) > 0 && (j.Steps[0].Name != "Set up job" || j.Steps[0].Number != 1) {
			r.gap(pos, "missing_setup", loc)
		}
		for index, st := range j.Steps {
			if st.Number != index+1 {
				r.gap(Position{Run: run.ID, Attempt: a.Number, Job: j.ID, Step: st.Number}, "missing_step_ordinal", loc)
			}
			if timedOut(st.Conclusion) && st.Conclusion != j.Conclusion && !timedOut(j.Conclusion) {
				r.gap(pos, "interrupted_step", loc)
			}
			if st.Conclusion == "" {
				r.gap(pos, "missing_step_outcome", loc)
			}
		}
		r.count("logs", one(j.Status == "ok"), 1, false)
		if j.Status != "ok" {
			kind := j.Status
			if !strings.HasSuffix(kind, "_log") && kind != "parser_failure" {
				kind += "_log"
			}
			r.gap(pos, kind, loc+"/logs")
		}
		if len(j.Steps) == 0 {
			r.gap(pos, "missing_steps", loc)
		}
	}
	if !accounted(j) {
		r.gap(pos, "unfinished_job", loc)
	}
	// The API has no independent total_count for individual steps.
	r.count("steps", len(j.Steps), 0, !skipped)
	defs := []model.Definition{}
	for _, d := range run.Config.Jobs {
		name := d.Name
		if name == "" {
			name = d.Key
		}
		if name != "" && name != "[redacted]" && (j.Name == name || strings.HasPrefix(j.Name, name+" (") && strings.HasSuffix(j.Name, ")")) {
			defs = append(defs, d)
		}
	}
	if run.Config.Status != "ok" {
		defs = nil
	}
	if len(defs) != 1 {
		r.gap(pos, "ambiguous_job", loc)
	}
	actions := map[string]bool{}
	for _, d := range defs {
		for _, u := range d.Uses {
			actions[u.Action] = true
		}
	}
	for _, ev := range j.Events {
		if ev.Kind == "group" {
			actions[ev.Action] = true
		}
	}
	resolvable := map[string]bool{}
	for key := range actions {
		path, ref, _ := strings.Cut(key, "@")
		parts := strings.Split(path, "/")
		if len(parts) >= 2 {
			resolvable[strings.ToLower(parts[0]+"/"+parts[1])+"@"+ref] = true
		}
	}
	for _, ev := range j.Events {
		path, ref, _ := strings.Cut(ev.Action, "@")
		if ev.Kind == "resolve" && !resolvable[strings.ToLower(path)+"@"+ref] {
			actions[ev.Action] = true
		}
	}
	var keys []string
	for key := range actions {
		keys = append(keys, key)
	}
	slices.Sort(keys)
	for _, action := range keys {
		comp, relevant := p.Lookup(action)
		if !relevant {
			continue
		}
		links := []string{rid, jid}
		if len(defs) == 1 && defs[0].Parent != "" {
			links = append(links, r.record(pos, "workflow", loc+"/callee", a.Started, defs[0].Parent+"@"+a.Revision, defs[0].ChildDigest))
		}
		r.attribute(pos, loc, j, defs, action, comp, p, links)
	}
}
func timed(st model.Step, ts string) bool { return overlaps(st, ts) }
func matches(st model.Step, action string, uses []model.Use) (string, bool) {
	if st.Name == "[redacted]" {
		return "", false
	}
	name := st.Name
	stage := "main"
	for _, s := range []string{"Pre", "Post"} {
		if strings.HasPrefix(name, s+" ") {
			stage = strings.ToLower(s)
			name = strings.TrimPrefix(name, s+" ")
			break
		}
	}
	for _, u := range uses {
		if u.Action == action && (u.Name != "" && name == u.Name || u.Name == "" && name == "Run "+action) {
			return stage, true
		}
	}
	return stage, false
}
func (r *Report) attribute(pos Position, loc string, j model.Job, defs []model.Definition, action string, c incidents.Component, p incidents.Pack, refs []string) {
	var uses []model.Use
	if len(defs) == 1 {
		uses = defs[0].Uses
	}
	declared := false
	expected := 0
	for _, u := range uses {
		if u.Action == action {
			declared = true
			expected++
		}
	}
	var sha string
	var conflicts []string
	setupOffset := len(refs)
	unsafeJoin := ambiguousLifecycle(j, uses, action) || j.Status != "ok" || !coherent(j) || len(defs) != 1
	// Do not infer a clean revision by merging a candidate pin and a
	// different historical observation. Keep all counter-observations.

	var resolvedAt string
	groups := map[int][]string{}
	handlerTime := map[int]string{}
	prepared := false
	_, ref, _ := strings.Cut(action, "@")

	ordered := sequence(j)
	for _, ev := range j.Events {
		if ev.Action != action && (ev.Kind != "resolve" || !strings.EqualFold(strings.Split(ev.Action, "@")[0], c.Repo) || !strings.HasSuffix(ev.Action, "@"+ref)) {
			continue
		}
		var bound []model.Step
		for _, st := range j.Steps {
			if timed(st, ev.Time) {
				bound = append(bound, st)
			}
		}
		if len(bound) > 1 && ordered != nil {
			var candidate model.Step
			if ev.Kind == "resolve" {
				candidate = j.Steps[0]
			} else if ev.Ordinal > 0 && ev.Ordinal <= len(ordered) {
				candidate = ordered[ev.Ordinal-1]
			}
			if selectBoundary(bound, candidate, j) && timed(candidate, ev.Time) {
				bound = []model.Step{candidate}
			}
		}
		ep := pos
		if len(bound) == 1 {
			ep.Step = bound[0].Number
		}
		eid := r.record(ep, ev.Kind, fmt.Sprintf("%s/logs/L%d/%s", loc, ev.Line, action), ev.Time, ev.Action+" "+ev.SHA, j.Digest)
		if len(bound) != 1 {
			unsafeJoin = true
			r.gap(ep, "ambiguous_boundary", loc)
			continue
		}
		st := bound[0]
		if ev.Kind == "group" {
			// Cleanup belongs to a distinct stage and never witnesses main.
			stage, ok := matches(st, action, uses)
			if stage == "post" && ok && len(groups) > 0 && st.Number > 1 && strings.HasPrefix(st.Name, "Post ") && st.Conclusion != "skipped" {
				groups[st.Number] = append(groups[st.Number], eid)
				handlerTime[st.Number] = ev.Time
				continue
			}
			if !ok || stage == "post" {
				unsafeJoin = true
				r.gap(ep, "ambiguous_group", loc)
				continue
			}
			groups[st.Number] = append(groups[st.Number], eid)
			handlerTime[st.Number] = ev.Time
		} else {
			if st.Number != 1 || st.Name != "Set up job" {
				unsafeJoin = true
				r.gap(ep, "untrusted_resolution", loc)
				continue
			}
			if sha != "" && sha == ev.SHA {
				r.gap(ep, "repeated_setup_observation", loc)
			}
			if sha != "" && sha != ev.SHA || model.SHA.MatchString(ref) && ref != ev.SHA {
				conflicts = append(conflicts, eid)
			}
			sha = ev.SHA
			resolvedAt = ev.Time
			prepared = st.Conclusion == "success"
			refs = append(refs, eid)
		}
	}

	if !declared {
		r.gap(pos, "unresolved_declaration", loc)
	}
	if len(conflicts) > 0 {
		conflicts = slices.Clone(refs[setupOffset:])
		conflicts = slices.Compact(conflicts)
		sha = ""
		r.gap(pos, "conflict", loc)
	}
	var steps []model.Step
	mains := 0
	for _, st := range j.Steps {
		if stage, ok := matches(st, action, uses); ok {
			steps = append(steps, st)
			if stage == "main" {
				mains++
			}
		}
	}
	if len(steps) == 0 {
		steps = []model.Step{{}}
	}
	if !uniqueLabels(uses, action, steps) || repeatedDisplay(uses, action) {
		for _, st := range steps {
			if st.Number > 0 {
				delete(groups, st.Number)
			}
		}
		unsafeJoin = true
		r.gap(pos, "ambiguous_label", loc)
	}
	if mains != expected && j.Conclusion != "skipped" {
		r.gap(pos, "missing_or_ambiguous_step", loc)
	}
	for _, st := range steps {
		f := Finding{Position: pos, Action: action, SHA: sha, Evidence: slices.Clone(refs), Counter: slices.Clone(conflicts), Execution: "UNKNOWN", Match: "UNKNOWN", Stage: "unknown", Window: "UNKNOWN", Limitation: "Handler entry cannot establish payload success or data access.", Next: "Preserve remaining logs and review workflow permissions and independent audit records."}
		f.Step = st.Number
		f.PhaseEvidence.Declared = declared
		if declared && !repeatedDisplay(uses, action) {
			for n, u := range uses {
				if u.Action == action {
					label := u.Name
					if label == "" {
						label = "Run " + action
					}
					if st.Name == label && expected == 1 {
						f.PhaseEvidence.Ordinal = n + 1
					}
				}
			}
		}
		f.Evidence = append(f.Evidence, groups[st.Number]...)
		f.ID = "F-" + model.Digest([]byte(r.Repo + "/" + p.ID + "/" + loc + fmt.Sprintf("/%d/%s", st.Number, action)))[:16]
		if st.Number != 0 && resolvedAt != "" && len(groups[st.Number]) > 0 && (model.Time(handlerTime[st.Number]).Before(model.Time(resolvedAt)) || model.Time(st.Start).Before(model.Time(resolvedAt)) && !timed(st, resolvedAt)) {
			f.Counter = append(f.Counter, groups[st.Number]...)
			r.gap(f.Position, "chronology_conflict", loc)
		}
		if declared {
			f.States = append(f.States, "DECLARED")
		}
		if sha != "" {
			f.States = append(f.States, "RESOLVED")
			if prepared {
				f.States = append(f.States, "DOWNLOADED")
			}
		}
		ts := ""
		if st.Number != 0 {
			f.Stage, _ = matches(st, action, uses)
			f.Evidence = append(f.Evidence, r.record(f.Position, "step", fmt.Sprintf("%s/steps/%d/%s", loc, st.Number, action), st.Start, st.Name+" "+st.Conclusion, ""))
			ts = st.Start
			if len(groups[st.Number]) == 1 {
				ts = handlerTime[st.Number]
			}
		}
		if !model.Time(ts).IsZero() && (p.Start != "" || p.End != "") {
			f.Window = "OVERLAP"
			if p.Start != "" && model.Time(ts).Before(model.Time(p.Start)) || p.End != "" && model.Time(ts).After(model.Time(p.End)) {
				f.Window = "OUTSIDE"
			}
		}
		switch {
		case repeatedDisplay(uses, action) || schedulesConflict(j):
			f.Execution = "UNKNOWN"
			f.Missing = append(f.Missing, "unique handler ordinal with independent step metadata")
			f.Alternatives = append(f.Alternatives, "The other named step can own the event. A skipped job cannot contain a live step.")
			r.gap(f.Position, "ambiguous_invocation", loc)
		case len(conflicts) > 0 || len(f.Counter) > 0:
			f.Execution = "CONFLICTING"
		case st.Conclusion == "skipped" && len(groups[st.Number]) > 0 || j.Conclusion == "skipped" && len(groups) > 0:
			f.Execution = "CONFLICTING"
			f.Counter = slices.Clone(f.Evidence)
			r.gap(f.Position, "conflict", loc)
		case f.Stage == "post" && !unsafeJoin && len(groups[st.Number]) > 0:
			f.Execution = "UNKNOWN"
			f.Missing = append(f.Missing, "independent post handler entry")
			r.gap(f.Position, "unproven_cleanup_entry", loc)
		case ambiguousLifecycle(j, uses, action) || (j.StatusAPI != "" && j.StatusAPI != "completed") || !declared:
			f.Execution = "UNKNOWN"
			r.gap(f.Position, "unclosed_context", loc)
		case (!unsafeJoin && st.Conclusion == "skipped") || j.Conclusion == "skipped":
			f.Execution = "SKIPPED"
			f.States = append(f.States, "SKIPPED")
		case !unsafeJoin && j.Conclusion != "skipped" && len(groups[st.Number]) == 1 && st.Number > 1 && declared && mains <= expected && f.Stage != "post" && (resolvedAt == "" || !model.Time(st.Start).Before(model.Time(resolvedAt)) || ordered != nil && timed(st, resolvedAt)) && slices.Contains([]string{"success", "failure", "cancelled", "neutral", "timed_out"}, st.Conclusion):
			f.Execution = "OBSERVED"
			if ordered != nil && len(groups[st.Number]) == 1 {
				f.States = append(f.States, "ORDER_CORROBORATED")
			}
			f.States = append(f.States, "STARTED", "EXECUTION_OBSERVED")
			switch st.Conclusion {
			case "failure":
				f.States = append(f.States, "FAILED")
			case "cancelled":
				f.States = append(f.States, "CANCELLED")
			default:
				f.States = append(f.States, "COMPLETED")
			}
		default:
			if j.Status == "ok" {
				f.Execution = "NOT_OBSERVED"
			}

			if len(groups[st.Number]) > 1 || !declared {
				f.States = append(f.States, "AMBIGUOUS")
			} else {
				f.States = append(f.States, "UNKNOWN")
			}
			f.Missing = append(f.Missing, "unique execution boundary")
			r.gap(f.Position, "ambiguous_attribution", loc)
		}
		if f.Execution != "CONFLICTING" {
			switch {
			case sha != "" && p.Confidence == "verified":
				f.Match = "NO_KNOWN_MATCH"
				if slices.Contains(c.SHAs, sha) {
					f.Match = "EXACT_KNOWN_BAD_MATCH"
				}
			case slices.Contains(c.Refs, ref) || slices.Contains(c.SHAs, ref) || slices.Contains(c.SHAs, sha):
				f.Match = "POTENTIAL_MATCH"
			}
		}
		path, _, _ := strings.Cut(action, "@")
		if strings.Join(strings.Split(path, "/")[2:], "/") != c.Path {
			r.gap(f.Position, "unsupported_component", loc)
			if f.Match == "EXACT_KNOWN_BAD_MATCH" {
				f.Match = "POTENTIAL_MATCH"
			}
		}
		if sha == "" && j.Conclusion != "skipped" {
			f.Missing = append(f.Missing, "unique historical SHA")
			r.gap(f.Position, "unresolved_identity", loc)
		}
		if sha != "" && !prepared {
			f.Missing = append(f.Missing, "successful setup")
			r.gap(f.Position, "unconfirmed_preparation", loc)
		}
		if j.Status != "ok" {
			f.Missing = append(f.Missing, "complete job log")
		}
		f.SourceTrust = "PLAINTEXT_UNAUTHENTICATED"
		f.ReportedExecution = f.Execution
		f.Assumptions = []string{"The log writer and action checkout are not independently authenticated.", "Service step outcomes do not prove code entry."}
		if f.Execution == "OBSERVED" {
			f.Execution = "REPORTED"
			f.States = slices.DeleteFunc(f.States, func(state string) bool {
				return slices.Contains([]string{"STARTED", "EXECUTION_OBSERVED", "COMPLETED", "FAILED", "CANCELLED"}, state)
			})
			f.States = append(f.States, "ENTRY_REPORTED", "ENTRY_UNVERIFIED")
			f.Missing = append(f.Missing, "independent authenticated handler entry")
			r.gap(f.Position, "unverified_entry_source", loc)
		}
		f.Verdict, f.Rule, f.Explanation = Decide(f.Execution, f.Match, prepared)
		r.count("resolution", one(sha != ""), 1, false)
		r.count("attribution", one(f.Execution == "OBSERVED" || f.Execution == "SKIPPED"), 1, false)
		r.count("incident", one(f.Match == "EXACT_KNOWN_BAD_MATCH" || f.Match == "NO_KNOWN_MATCH"), 1, false)
		r.Affected = r.Affected || f.Verdict == "KNOWN_BAD_EXECUTION"
		r.Alert = r.Alert || f.Verdict == "KNOWN_BAD_EXECUTION" || f.Verdict == "KNOWN_BAD_DOWNLOAD" || f.Verdict == "POTENTIAL_EXPOSURE"
		explainInvocation(&f, j, st, prepared, declared)
		r.Findings = append(r.Findings, f)
	}
}
func Decide(execution, match string, prepared bool) (string, string, string) {
	switch {
	case execution == "CONFLICTING":
		return "CONFLICTING_EVIDENCE", "RW01", "The same invocation has mutually inconsistent observations."
	case execution == "SKIPPED":
		return "SKIPPED_ACTION", "RW02", "The job or this lifecycle step was skipped."
	case match == "EXACT_KNOWN_BAD_MATCH" && prepared:
		return "KNOWN_BAD_DOWNLOAD", "RW04", "Plaintext setup reports preparation of the matching revision. Its writer and handler entry remain unauthenticated."
	case match == "POTENTIAL_MATCH" || match == "EXACT_KNOWN_BAD_MATCH":
		return "POTENTIAL_EXPOSURE", "RW05", "A reference or revision warrants review. Evidence for attributed execution is insufficient."
	case match == "NO_KNOWN_MATCH" && (execution == "OBSERVED" || execution == "REPORTED"):
		return "NO_MATCH_OBSERVED", "RW06", "The resolved revision is outside the selected list."
	default:
		return "INCONCLUSIVE", "RW07", "Insufficient evidence to decide."
	}
}
