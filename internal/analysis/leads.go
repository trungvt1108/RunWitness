package analysis

import (
	"cmp"
	"fmt"
	"slices"
	"strings"

	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
)

// Lead is an investigation queue item. Its priority never authenticates entry.
type Lead struct {
	Position
	ID          string   `json:"id"`
	Repo        string   `json:"repo"`
	Workflow    string   `json:"workflow"`
	Action      string   `json:"action"`
	SHA         string   `json:"sha"`
	Stage       string   `json:"stage"`
	Priority    string   `json:"priority"`
	IOCMatch    string   `json:"ioc_match"`
	Findings    []string `json:"findings"`
	Evidence    []string `json:"evidence"`
	Source      string   `json:"source"`
	SourceTrust string   `json:"source_trust"`
	Uncertainty []string `json:"uncertainty"`
	Counter     []string `json:"counter_evidence"`
	GapIDs      []string `json:"gap_ids"`
	Next        string   `json:"next"`
}

func leadPriority(f Finding, p incidents.Pack) string {
	component, ok := p.Lookup(f.Action)
	path, ref, _ := strings.Cut(f.Action, "@")
	if !ok || strings.Join(strings.Split(path, "/")[2:], "/") != component.Path || f.Execution == "CONFLICTING" || !f.PhaseEvidence.Declared {
		return "INSUFFICIENT_EVIDENCE"
	}
	if f.Execution == "SKIPPED" {
		return "CONFIGURATION_REFERENCE"
	}
	if f.Match == "EXACT_KNOWN_BAD_MATCH" && f.Execution == "REPORTED" && f.ReportedExecution == "OBSERVED" && f.Step > 0 {
		return "HIGH_PRIORITY_REVIEW"
	}
	if f.Match == "EXACT_KNOWN_BAD_MATCH" && slices.Contains(f.States, "DOWNLOADED") {
		return "POTENTIAL_EXPOSURE"
	}
	if f.Match == "POTENTIAL_MATCH" && f.SHA == "" && (slices.Contains(component.Refs, ref) || slices.Contains(component.SHAs, ref)) {
		return "CONFIGURATION_REFERENCE"
	}
	return "INSUFFICIENT_EVIDENCE"
}

func componentKey(f Finding) string {
	return fmt.Sprintf("%d/%d/%d/%s/%s", f.Run, f.Attempt, f.Job, f.Action, f.SHA)
}

func leadKey(pos Position, stage, action, sha string) string {
	return fmt.Sprintf("%d/%d/%d/%d/%s/%s/%s", pos.Run, pos.Attempt, pos.Job, pos.Step, stage, action, sha)
}

func priorityOrder(priority string) int {
	return slices.Index([]string{"HIGH_PRIORITY_REVIEW", "POTENTIAL_EXPOSURE", "CONFIGURATION_REFERENCE", "INSUFFICIENT_EVIDENCE"}, priority)
}

func uniqueStrings(values []string) []string {
	result := slices.Clone(values)
	slices.Sort(result)
	return slices.Compact(result)
}

func (r *Report) buildTriage(src model.Source, p incidents.Pack) {
	r.Leads = []Lead{}
	workflows := map[int64]string{}
	for _, run := range src.Runs {
		workflows[run.ID] = run.Workflow
	}
	reported := map[string]bool{}
	skippedMain := map[string]bool{}
	ambiguousStage := map[Position]bool{}
	for _, run := range src.Runs {
		for _, attempt := range run.History {
			for _, job := range attempt.Jobs {
				for _, ev := range job.Events {
					if ev.Kind != "group" {
						continue
					}
					var bound []model.Step
					for _, st := range job.Steps {
						if timed(st, ev.Time) {
							bound = append(bound, st)
						}
					}
					if len(bound) > 1 {
						for _, st := range bound {
							ambiguousStage[Position{Run: run.ID, Attempt: attempt.Number, Job: job.ID, Step: st.Number}] = true
						}
					}
				}
			}
		}
	}
	for _, f := range r.Findings {
		if f.Execution == "REPORTED" && f.ReportedExecution == "OBSERVED" && !ambiguousStage[f.Position] {
			reported[componentKey(f)] = true
		}
		if f.Stage == "main" && f.Execution == "SKIPPED" {
			skippedMain[componentKey(f)] = true
		}
	}
	gapsByPosition := map[Position][]string{}
	for _, gap := range r.Gaps {
		gapsByPosition[gap.Position] = append(gapsByPosition[gap.Position], gap.ID)
	}
	queue := map[string]int{}
	for _, f := range r.Findings {
		if f.Match == "NO_KNOWN_MATCH" {
			continue
		}
		priority := leadPriority(f, p)
		position, stage := f.Position, f.Stage
		if ambiguousStage[f.Position] && priority == "HIGH_PRIORITY_REVIEW" {
			priority = "POTENTIAL_EXPOSURE"
		}
		if f.Execution != "REPORTED" || f.ReportedExecution != "OBSERVED" || ambiguousStage[f.Position] {
			if reported[componentKey(f)] {
				continue
			}
			position.Step = 0
			stage = "unknown"
			if skippedMain[componentKey(f)] && priority == "POTENTIAL_EXPOSURE" {
				priority = "CONFIGURATION_REFERENCE"
			}
		}
		key := leadKey(position, stage, f.Action, f.SHA)
		index, exists := queue[key]
		if !exists {
			index = len(r.Leads)
			queue[key] = index
			r.Leads = append(r.Leads, Lead{Position: position, ID: "L-" + model.Digest([]byte(r.Repo + "/" + key))[:20], Repo: r.Repo, Workflow: workflows[f.Run], Action: f.Action, SHA: f.SHA, Stage: stage, Priority: priority, IOCMatch: f.Match, Source: r.Origin, SourceTrust: f.SourceTrust, Next: "Review the pinned workflow and attempt-specific evidence. Obtain independent entry evidence before asserting execution."})
		}
		lead := &r.Leads[index]
		if priorityOrder(priority) < priorityOrder(lead.Priority) {
			lead.Priority = priority
			lead.IOCMatch = f.Match
		}
		lead.Findings = append(lead.Findings, f.ID)
		lead.Evidence = append(lead.Evidence, f.Evidence...)
		lead.Counter = append(lead.Counter, f.Counter...)
		lead.Uncertainty = append(lead.Uncertainty, f.Missing...)
		lead.Uncertainty = append(lead.Uncertainty, f.Alternatives...)
		lead.Uncertainty = append(lead.Uncertainty, f.Assumptions...)
		if position.Step == 0 {
			lead.Uncertainty = append(lead.Uncertainty, "Candidate is bound only to the job and component; handler identity remains unresolved.")
		}
		for _, ancestor := range []Position{{}, {Run: f.Run}, {Run: f.Run, Attempt: f.Attempt}, {Run: f.Run, Attempt: f.Attempt, Job: f.Job}, f.Position} {
			lead.GapIDs = append(lead.GapIDs, gapsByPosition[ancestor]...)
		}
	}
	for i := range r.Leads {
		lead := &r.Leads[i]
		lead.Findings = uniqueStrings(lead.Findings)
		lead.Evidence = uniqueStrings(lead.Evidence)
		lead.Counter = uniqueStrings(lead.Counter)
		lead.GapIDs = uniqueStrings(lead.GapIDs)
		lead.Uncertainty = uniqueStrings(lead.Uncertainty)
		switch lead.Priority {
		case "HIGH_PRIORITY_REVIEW":
			lead.Next = "Prioritize the reported matching revision and stage. Review independent audit or runner records for entry and impact."
		case "POTENTIAL_EXPOSURE":
			lead.Next = "Preserve this job's setup and remaining logs, check the historical component revision, and locate stage-specific observations."
		case "CONFIGURATION_REFERENCE":
			lead.Next = "Review the declaration and skip conditions. A reference or preparation alone does not establish handler entry."
		}
	}
	slices.SortFunc(r.Leads, func(a, b Lead) int {
		return cmp.Or(cmp.Compare(priorityOrder(a.Priority), priorityOrder(b.Priority)), cmp.Compare(a.Run, b.Run), cmp.Compare(a.Attempt, b.Attempt), cmp.Compare(a.Job, b.Job), cmp.Compare(a.Step, b.Step), cmp.Compare(a.ID, b.ID))
	})
	r.triageCounts()
}

func (r *Report) triageCounts() {
	r.TriageCounts = map[string]Metric{}
	r.TriageDefinitions = map[string]string{
		"leads":             "Distinct queue items. Source-correlated stages retain their step. Preparation and unresolved candidates aggregate at job/component/revision scope.",
		"sha_matches":       "Distinct job/component/revision observations matching the incident SHA, divided by all resolved job/component/revision observations.",
		"reported_main":     "Distinct source-reported main records divided by distinct candidate main records. Reports do not authenticate code entry.",
		"reported_pre":      "Distinct source-reported pre records divided by candidate pre records.",
		"reported_post":     "Distinct source-reported post records divided by candidate post records.",
		"authenticated":     "Authenticated entry records divided by all distinct finding records. Current sources supply no authenticated entry channel.",
		"scoped_exclusions": "Investigations with a closed direct supplied scope divided by this one investigation.",
		"unresolved":        "Investigations withholding the forensic decision divided by this one investigation.",
		"missing_attempts":  "Distinct explicitly detected missing attempt gaps divided by expected attempts. Undiscoverable attempts are outside the denominator.",
		"missing_logs":      "Distinct job log availability gaps divided by the visible log inventory.",
		"nested_gaps":       "Distinct unsupported component or workflow gap IDs divided by all distinct gap IDs.",
		"conflicts":         "Distinct conflict gap IDs divided by all distinct gap IDs.",
	}
	all := map[string]Finding{}
	resolved := map[string]bool{}
	matched := map[string]bool{}
	stages := map[string]map[string]Finding{"main": {}, "pre": {}, "post": {}}
	for _, f := range r.Findings {
		key := leadKey(f.Position, f.Stage, f.Action, f.SHA)
		all[key] = f
		if f.SHA != "" {
			resolved[componentKey(f)] = true
			if f.Match == "EXACT_KNOWN_BAD_MATCH" {
				matched[componentKey(f)] = true
			}
		}
		if rows, ok := stages[f.Stage]; ok {
			rows[key] = f
		}
	}
	authenticated := 0
	for _, f := range all {
		if f.Execution == "OBSERVED" {
			authenticated++
		}
	}
	set := func(key string, n, d int) {
		status := "ACCOUNTED"
		if n > d {
			status = "UNKNOWN"
		}
		if d == 0 {
			status = "NOT_APPLICABLE"
		}
		r.TriageCounts[key] = Metric{n, d, status}
	}
	set("leads", len(r.Leads), len(all))
	for _, priority := range []string{"HIGH_PRIORITY_REVIEW", "POTENTIAL_EXPOSURE", "CONFIGURATION_REFERENCE", "INSUFFICIENT_EVIDENCE"} {
		n := 0
		for _, l := range r.Leads {
			if l.Priority == priority {
				n++
			}
		}
		set(priority, n, len(r.Leads))
		r.TriageDefinitions[priority] = "Queue items with this rule-based priority divided by all queue items."
	}
	set("sha_matches", len(matched), len(resolved))
	set("authenticated", authenticated, len(all))
	if authenticated == 0 {
		metric := r.TriageCounts["authenticated"]
		metric.Status = "NOT_DEMONSTRATED"
		r.TriageCounts["authenticated"] = metric
	}
	for stage, rows := range stages {
		n := 0
		for _, f := range rows {
			if f.Execution == "REPORTED" && f.ReportedExecution == "OBSERVED" {
				n++
			}
		}
		set("reported_"+stage, n, len(rows))
	}
	set("scoped_exclusions", one(r.Decision == "NEGATIVE"), 1)
	set("unresolved", one(r.Decision == "ABSTAIN"), 1)
	gaps := map[string]Gap{}
	for _, g := range r.Gaps {
		gaps[g.ID] = g
	}
	missingAttempts, nested, conflicts := 0, 0, 0
	missingLogJobs := map[Position]bool{}
	for _, g := range gaps {
		if g.Kind == "missing_attempt" {
			missingAttempts++
		}
		if g.Job > 0 && (strings.HasSuffix(g.Kind, "_log") || g.Kind == "parser_failure" || g.Kind == "unsupported_log") {
			position := g.Position
			position.Step = 0
			missingLogJobs[position] = true
		}
		if strings.Contains(g.Kind, "component") || strings.Contains(g.Kind, "workflow") || strings.Contains(g.Kind, "call_graph") {
			nested++
		}
		if strings.Contains(g.Kind, "conflict") {
			conflicts++
		}
	}
	set("missing_attempts", missingAttempts, r.Coverage["attempts"].Expected)
	set("missing_logs", len(missingLogJobs), r.Coverage["logs"].Expected)
	set("nested_gaps", nested, len(gaps))
	set("conflicts", conflicts, len(gaps))
}
