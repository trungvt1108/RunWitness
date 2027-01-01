package analysis

import (
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"strings"
)

type StageFacts struct {
	Declared     bool   `json:"invocation_declared"`
	Registration string `json:"registration"`
	Entry        string `json:"entry"`
	Result       string `json:"outcome"`
	Join         string `json:"join"`
	Ordinal      int    `json:"declaration_ordinal,omitempty"`
}
type GapOwner struct {
	ID             string `json:"id"`
	Scope          string `json:"scope"`
	Source         string `json:"source"`
	Impact         string `json:"impact"`
	Recovery       string `json:"recovery"`
	EvidenceClass  string `json:"affected_evidence"`
	DecisionEffect string `json:"affected_decisions"`
}

func issuePosition(locator string) Position {
	var p Position
	// Collection uses absolute API paths, projections use logical paths.
	l := strings.TrimPrefix(locator, "/actions/")
	if _, err := fmt.Sscanf(l, "runs/%d/attempts/%d/jobs/%d", &p.Run, &p.Attempt, &p.Job); err != nil && p.Run < 1 {
		return Position{}
	}
	return p
}

// Reject an empty match set as a negative witness. A deliberately scoped
// non-match needs an observed alternative with an independent resolution.
func (r *Report) limitDecision(s model.Source, p incidents.Pack) {
	for _, f := range r.Findings {
		if f.Stage == "post" && f.Execution != "SKIPPED" && !r.Affected {
			r.Decision = "ABSTAIN"
			r.Target = "UNRESOLVED"
		}
	}
	if r.Decision != "ABSTAIN" || r.Affected || len(r.Findings) != 0 || len(r.Gaps) != 0 || len(s.Runs) == 0 {
		return
	}
	n := 0
	for _, run := range s.Runs {
		if run.Config.Status != "ok" || run.Attempts != len(run.History) {
			return
		}
		for _, a := range run.History {
			if len(a.Jobs) == 0 || a.Expected != len(a.Jobs) {
				return
			}
			for _, j := range a.Jobs {
				if j.Conclusion == "skipped" {
					continue
				}
				if j.Status != "ok" || !terminal(j) || !coherent(j) || len(j.Steps) < 2 || j.Steps[0].Conclusion != "success" || sequence(j) == nil {
					return
				}
				var defs []model.Definition
				for _, d := range run.Config.Jobs {
					label := d.Name
					if label == "" {
						label = d.Key
					}
					if label == j.Name || strings.HasPrefix(j.Name, label+" (") {
						defs = append(defs, d)
					}
				}
				if len(defs) != 1 || len(defs[0].Uses) == 0 {
					return
				}
				log := map[string]string{}
				for _, ev := range j.Events {
					if _, relevant := p.Lookup(ev.Action); relevant {
						return
					}
					if ev.Kind != "resolve" {
						continue
					}
					if !timed(j.Steps[0], ev.Time) || log[ev.Action] != "" {
						return
					}
					log[ev.Action] = ev.SHA
				}
				for _, use := range defs[0].Uses {
					if _, ok := p.Lookup(use.Action); ok {
						return
					}
					if log[use.Action] == "" || strings.Count(strings.Split(use.Action, "@")[0], "/") != 1 {
						return
					}
					n++
				}
			}
		}
	}
	if n > 0 {
		r.Decision = "NEGATIVE"
		r.Target = "OTHER_DIRECT_REPOSITORIES_ONLY"
		r.Boundaries = append(r.Boundaries, fmt.Sprintf("%d scoped direct declarations are in other repositories under the supplied historical names. No closure for aliases, nested actions or hidden runner behaviour.", n))
	}
}

type ArchiveRecord struct {
	Position
	model.ArchiveLedger
}

func (r *Report) annotate(s model.Source) {
	for _, run := range s.Runs {
		for _, a := range run.History {
			if a.Reconciliation != nil {
				r.Histories = append(r.Histories, ArchiveRecord{Position{Run: run.ID, Attempt: a.Number}, *a.Reconciliation})
			}
		}
	}
	for i := range r.Gaps {
		g := &r.Gaps[i]
		g.Scope = "investigation"
		if g.Locator == "repository" {
			g.Scope = "repository"
		}
		if g.Run > 0 {
			g.Scope = "run"
		}
		if g.Attempt > 0 {
			g.Scope = "attempt"
		}
		if g.Job > 0 {
			g.Scope = "job"
		}
		if g.Step > 0 {
			g.Scope = "step"
		}
		g.EvidenceClass = g.Locator
		g.Source = s.Origin
		g.Recovery = "UNRESOLVED"
		g.DecisionEffect = "blocks exclusion in this scope; independent observations elsewhere remain available"
		g.Impact = "BLOCKING"
		g.ID = "G-" + model.Digest([]byte(fmt.Sprintf("%s/%d/%d/%d/%d/%s/%s", r.Repo, g.Run, g.Attempt, g.Job, g.Step, g.Kind, g.Locator)))[:20]
		if g.Scope == "attempt" && strings.Contains(g.Kind, "archive") {
			g.EvidenceClass = "attempt ZIP and job-by-job retrieval"
			g.DecisionEffect = "native archive coverage only; check attempt-specific job witnesses"
			g.Recovery = "NATIVE_INCOMPLETE"
			for _, receipt := range r.Histories {
				if receipt.Run == g.Run && receipt.Attempt == g.Attempt && receipt.Census == "AVAILABLE_BY_JOB" {
					g.Recovery = "INDIVIDUAL_LOGS_RETAINED"
				}
			}
			g.Impact = "INVENTORY"
		}
	}
	r.linkGaps()
	for i := range r.Findings {
		f := &r.Findings[i]
		lifecycle := &f.PhaseEvidence
		lifecycle.Registration = "UNKNOWN"
		lifecycle.Entry = "UNKNOWN"
		lifecycle.Result = f.StepStatus
		lifecycle.Join = fmt.Sprintf("%s/%d.%d/%d/%d/%s/%s", r.Repo, f.Run, f.Attempt, f.Job, f.Step, f.Stage, f.Action)
		if f.StepStatus == "" {
			lifecycle.Result = "UNKNOWN"
		}
		switch f.Execution {
		case "SKIPPED":
			lifecycle.Entry = "SKIPPED"
		case "REPORTED":
			lifecycle.Entry = "ENTRY_REPORTED_UNVERIFIED"
		case "OBSERVED":
			lifecycle.Entry = "EXECUTION_OBSERVED"
			if f.Stage == "main" {
				lifecycle.Registration = "NOT_APPLICABLE"
			}
		case "CONFLICTING":
			lifecycle.Entry = "CONFLICTING"
		default:
			f.Alternatives = append(f.Alternatives, "A runner-shaped line may originate in a neighbouring step. Compare the immutable declaration, lifecycle and service-issued ordinal.")
		}
		f.Reasoning = append(f.Reasoning, "Times denote source precision buckets, not an exact order inside a shared bucket. "+lifecycle.Join)
		if f.Stage == "post" {
			lifecycle.Registration = "NOT_PROVEN"
			if f.Step > 0 && f.StepStatus != "" {
				lifecycle.Registration = "CLEANUP_ROW_LISTED"
			}
			if f.Execution == "UNKNOWN" || f.Execution == "NOT_OBSERVED" {
				f.States = append(f.States, "ENTRY_UNPROVEN")
			}
			f.Alternatives = append(f.Alternatives, "Scheduling cleanup does not demonstrate entry into cleanup code.")
			f.Limitation += " A main boundary cannot establish cleanup registration or post entry."
		}
	}
}

// Use a position index to avoid a job by global gaps Cartesian product.
// Context references are compact. The whole ledger remains in Report.Gaps.
func (r *Report) linkGaps() {
	byJob := map[Position][]int{}
	for i, g := range r.Gaps {
		p := g.Position
		p.Step = 0
		byJob[p] = append(byJob[p], i)
	}
	for idx := range r.Jobs {
		job := &r.Jobs[idx]
		for _, p := range []Position{{}, {Run: job.Run}, {Run: job.Run, Attempt: job.Attempt}, job.Position} {
			for _, k := range byJob[p] {
				g := r.Gaps[k]
				switch {
				case p.Run == 0:
					job.Context = append(job.Context, g.ID)
				case p.Job == 0:
					job.Inherited = append(job.Inherited, g.ID)
				default:
					job.Local = append(job.Local, g.ID)
				}
				if g.Impact == "BLOCKING" && p.Run > 0 {
					job.Blocking = append(job.Blocking, g.ID)
				}
			}
		}
	}
}
