package analysis

import (
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"slices"
	"strings"
)

// directExclusion closes the supplied direct-use inventory. It cannot
// exclude hidden nested actions, deleted jobs or an untrusted producer.
func directExclusion(src model.Source, p incidents.Pack) bool {
	if src.Expected != len(src.Runs) || len(src.Runs) == 0 || p.Confidence != "verified" {
		return false
	}
	for _, i := range src.Issues {
		if !i.Recovered && !strings.Contains(i.Kind, "archive") {
			return false
		}
	}
	for _, run := range src.Runs {
		if run.Attempts != len(run.History) || len(run.History) == 0 {
			return false
		}
		for _, a := range run.History {
			cfg := run.Config
			if a.Workflow != nil && a.Revision == run.Head && run.Head != "" {
				cfg = *a.Workflow
			}
			if cfg.Status != "ok" || a.Expected != len(a.Jobs) || len(a.Jobs) == 0 {
				return false
			}
			for _, j := range a.Jobs {
				if carried(a, j) || schedulesConflict(j) || !terminal(j) {
					return false
				}
				if j.Conclusion == "skipped" {
					continue
				}
				if j.Status != "ok" || !coherent(j) || len(j.Steps) < 2 || j.Steps[0].Conclusion != "success" {
					return false
				}
				for index, step := range j.Steps {
					if step.Number != index+1 {
						return false
					}
				}
				var defs []model.Definition
				for _, d := range cfg.Jobs {
					name := d.Name
					if name == "" {
						name = d.Key
					}
					if name != "" && (j.Name == name || strings.HasPrefix(j.Name, name+" (") && strings.HasSuffix(j.Name, ")")) {
						defs = append(defs, d)
					}
				}
				if len(defs) != 1 || defs[0].Calls != "" || len(defs[0].Uses) == 0 {
					return false
				}
				for _, ev := range j.Events {
					c, relevant := p.Lookup(ev.Action)
					path, _, _ := strings.Cut(ev.Action, "@")
					if !relevant || strings.Join(strings.Split(path, "/")[2:], "/") != c.Path {
						continue
					}
					if !slices.ContainsFunc(defs[0].Uses, func(u model.Use) bool { return u.Action == ev.Action }) {
						return false
					}
				}
				for _, u := range defs[0].Uses {
					c, ok := p.Lookup(u.Action)
					path, ref, _ := strings.Cut(u.Action, "@")
					if !ok {
						continue
					}
					if strings.Join(strings.Split(path, "/")[2:], "/") != c.Path {
						return false
					}
					var steps []model.Step
					labels := 0
					for _, v := range defs[0].Uses {
						if mainLabel(v) == mainLabel(u) {
							labels++
						}
					}
					for _, st := range j.Steps {
						if st.Name == mainLabel(u) {
							steps = append(steps, st)
						}
					}
					if labels != 1 || len(steps) != 1 {
						return false
					}
					st := steps[0]
					if st.Conclusion == "skipped" {
						// Main may be skipped after a pre entry. A scheduled
						// post callback also leaves the full lifecycle open.
						for _, phase := range j.Steps {
							if (phase.Name == "Pre "+mainLabel(u) || phase.Name == "Post "+mainLabel(u)) && phase.Conclusion != "skipped" {
								return false
							}
						}
						for _, ev := range j.Events {
							if ev.Kind == "group" && ev.Action == u.Action {
								return false
							}
						}
						continue
					}
					if model.SHA.MatchString(ref) && !slices.Contains(c.SHAs, ref) {
						for _, ev := range j.Events {
							root := strings.Join(strings.Split(path, "/")[:2], "/") + "@" + ref
							if ev.Kind == "resolve" && (ev.Action == u.Action || strings.EqualFold(ev.Action, root)) && ev.SHA != ref {
								return false
							}
						}
						continue
					}
					return false
				}
			}
		}
	}
	return true
}
