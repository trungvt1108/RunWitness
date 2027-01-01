// Package parser reduces untrusted source bytes to small, non-executable projections.
package parser

import (
	"bufio"
	"cmp"
	"errors"
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/model"
	"go.yaml.in/yaml/v4"
	"maps"
	"regexp"
	"slices"
	"strings"
	"unicode"
	"unicode/utf8"
)

var sensitive = regexp.MustCompile(`(?i)gh[pousr]_|github_pat_|bearer |://|[?&]|[A-Za-z0-9_]{48,}|password|token=|secret=`)

func Label(s string) string {
	if len(s) > 256 || sensitive.MatchString(s) || strings.IndexFunc(s, func(r rune) bool { return !unicode.IsPrint(r) }) >= 0 {
		return "[redacted]"
	}
	return s
}
func str(v any) string { s, _ := v.(string); return Label(s) }
func perms(v any) []string {
	if s := str(v); s == "write-all" || s == "read-all" {
		return []string{s}
	}
	if v == nil {
		return nil
	}
	m, ok := v.(map[string]any)
	if !ok {
		return []string{"UNKNOWN"}
	}
	if len(m) == 0 {
		return []string{"none"}
	}
	var p []string
	for k, v := range m {
		val := str(v)
		if !model.ID.MatchString(k) || !slices.Contains([]string{"read", "write", "none"}, val) {
			return []string{"UNKNOWN"}
		}
		p = append(p, k+":"+val)
	}
	slices.Sort(p)
	return p
}

var secrets = regexp.MustCompile(`(?i)\$\{\{[^}\n]*?\bsecrets\.([a-z_][a-z0-9_]*)`)

func Workflow(data string) model.Config {
	if data == "" {
		return model.Config{Status: "missing_workflow"}
	}
	c := model.Config{Digest: model.Digest([]byte(data)), Status: "parser_failure"}
	var w struct {
		Permissions any `yaml:"permissions"`
		Jobs        map[string]struct {
			Name  string
			Uses  string
			Steps []struct {
				Uses string
				Name string
				Run  string
			}
			Permissions any
			Environment any
			Runner      any `yaml:"runs-on"`
		} `yaml:"jobs"`
	}
	if len(data) > 1<<20 || !utf8.ValidString(data) || yaml.Load([]byte(data), &w, yaml.WithUniqueKeys()) != nil || len(w.Jobs) == 0 || len(w.Jobs) > 512 {
		return c
	}
	c.Status = "ok"
	hasLocalCall := false
	c.Permissions = perms(w.Permissions)
	for _, m := range secrets.FindAllStringSubmatch(data, 1000) {
		c.Secrets = append(c.Secrets, Label(m[1]))
	}
	slices.Sort(c.Secrets)
	c.Secrets = slices.Compact(c.Secrets)
	for _, k := range slices.Sorted(maps.Keys(w.Jobs)) {
		v := w.Jobs[k]
		d := model.Definition{Key: Label(k), Name: Label(v.Name), Permissions: perms(v.Permissions), Environment: str(v.Environment), Runner: str(v.Runner)}
		if m, ok := v.Environment.(map[string]any); ok {
			d.Environment = str(m["name"])
		}
		if xs, ok := v.Runner.([]any); ok {
			for _, x := range xs {
				if str(x) == "self-hosted" {
					d.Runner = "self-hosted"
				}
			}
		}
		d.Deployment = d.Environment != "" || strings.Contains(strings.ToLower(k), "deploy")
		if strings.HasPrefix(v.Uses, "./.github/workflows/") && len(v.Steps) == 0 && Label(v.Uses) == v.Uses {
			d.Calls = v.Uses
			hasLocalCall = true
		}
		if d.Calls == "" && (v.Uses != "" || len(v.Steps) == 0) {
			c.Status = "unsupported_workflow"
		}
		shellNames := map[string]bool{}
		for _, step := range v.Steps {
			if step.Run != "" {
				name := step.Name
				if name == "" {
					name = "Run " + strings.SplitN(step.Run, "\n", 2)[0]
				}
				shellNames[name] = true
			}
		}
		for _, step := range v.Steps {
			if step.Uses == "" {
				continue
			}
			if !model.ActionRE.MatchString(step.Uses) || Label(step.Uses) != step.Uses {
				c.Status = "unsupported_workflow"
				continue
			}
			label := step.Name
			if label == "" {
				label = "Run " + step.Uses
			}
			if shellNames[label] || shellNames["Pre "+label] || shellNames["Post "+label] || strings.HasPrefix(label, "Post ") || strings.HasPrefix(label, "Pre ") {
				c.Status = "ambiguous_step_label"
				continue
			}
			d.Uses = append(d.Uses, model.Use{Action: step.Uses, Name: Label(step.Name)})
			if strings.HasPrefix(strings.ToLower(step.Uses), "actions/upload-artifact@") {
				d.Publication = true
			}
		}
		c.Jobs = append(c.Jobs, d)
	}
	if c.Status == "ok" && hasLocalCall {
		c.Status = "reusable_call"
	}
	slices.SortFunc(c.Jobs, func(a, b model.Definition) int { return cmp.Compare(a.Key, b.Key) })
	return c
}

var download = regexp.MustCompile(`^Download action repository '([^']+)' \(SHA:([a-fA-F0-9]{40})\)$`)
var immutable = regexp.MustCompile(`^##\[group\]Download immutable action package '([^']+)'$`)

func Log(j *model.Job) {
	data := j.Log
	j.Log = ""
	j.Digest = ""
	j.Events = nil
	if j.Status != "ok" {
		return
	}
	if len(data) == 0 {
		j.Status = "missing"
		return
	}
	j.Digest = model.Digest([]byte(data))
	if len(data) > 16<<20 || !utf8.ValidString(data) {
		j.Status = "parser_failure"
		return
	}
	sc := bufio.NewScanner(strings.NewReader(strings.TrimPrefix(data, "\ufeff")))
	sc.Buffer(make([]byte, 4096), 256<<10)
	n, timed := 0, 0
	j.Groups = 0
	pending := ""
	for sc.Scan() {
		n++
		ts, line, ok := strings.Cut(sc.Text(), " ")
		if !ok || model.Time(ts).IsZero() {
			if strings.Contains(line, "Download action repository '") || strings.Contains(line, "##[group]Run ") {
				j.Status = "unsupported_log"
			}
			continue
		}
		timed++
		if pending != "" && strings.HasPrefix(line, "##[") {
			j.Status = "unsupported_log"
			pending = ""
		}
		ev := model.Event{Time: ts, Line: n}
		switch {
		case strings.HasPrefix(line, "Download action repository "):
			if j.Groups > 0 {
				j.Status = "unsupported_log"
			}
			m := download.FindStringSubmatch(line)
			if m == nil {
				j.Status = "unsupported_log"
				continue
			}
			ev.Action = m[1]
			ev.SHA = strings.ToLower(m[2])
			ev.Kind = "resolve"
		case strings.HasPrefix(line, "##[group]Download immutable action"):
			if j.Groups > 0 {
				j.Status = "unsupported_log"
			}
			m := immutable.FindStringSubmatch(line)
			if m == nil {
				j.Status = "unsupported_log"
				continue
			}
			pending = m[1]
			continue
		case pending != "" && strings.HasPrefix(line, "Source commit SHA: "):
			ev.Action = pending
			pending = ""
			ev.Kind = "resolve"
			ev.SHA = strings.ToLower(strings.TrimPrefix(line, "Source commit SHA: "))
			if !model.SHA.MatchString(ev.SHA) {
				j.Status = "parser_failure"
				continue
			}
		case strings.HasPrefix(line, "##[group]Run "):
			j.Groups++
			ev.Ordinal = j.Groups
			ev.Action = strings.TrimPrefix(line, "##[group]Run ")
			ev.Kind = "group"
			if !model.ActionRE.MatchString(ev.Action) {
				continue
			}

		default:
			continue
		}
		if !model.ActionRE.MatchString(ev.Action) || Label(ev.Action) != ev.Action {
			j.Status = "unsupported_log"
			continue
		}
		if len(j.Events) >= 10000 {
			j.Status = "parser_failure"
			return
		}
		j.Events = append(j.Events, ev)
	}
	if timed == 0 || pending != "" {
		j.Status = "unsupported_log"
	}
	if sc.Err() != nil {
		j.Status = "parser_failure"
	}
}
func NormalizeJob(j *model.Job) {
	j.Name = Label(j.Name)
	j.StatusAPI = Label(j.StatusAPI)
	j.CancelSource = Label(j.CancelSource)
	j.Runner = Label(j.Runner)
	j.Conclusion = Label(j.Conclusion)
	for i := range j.Steps {
		st := &j.Steps[i]
		st.Name = Label(st.Name)
		st.Conclusion = Label(st.Conclusion)
		st.Start = Label(st.Start)
		st.End = Label(st.End)
	}
	slices.SortFunc(j.Steps, func(a, b model.Step) int { return cmp.Compare(a.Number, b.Number) })
	Log(j)
}
func Import(b []byte) (model.Source, error) {
	var s model.Source
	if err := model.Decode(b, &s); err != nil {
		return s, err
	}
	if len(s.Runs) == 0 {
		return s, errors.New("empty input")
	}
	if len(s.Issues) > 0 {
		return s, errors.New("fixture import cannot discard collection issues, verify the original case instead")
	}
	if s.Version != "" && s.Version != "1" || s.Scope != nil {
		return s, errors.New("expected a v1 offline fixture without collection scope")
	}
	s.Origin = "import"
	s.Version = "1"
	s.Issues = nil
	s.Requests = 0
	s.RepoID = 0
	s.Since = ""
	s.Until = ""
	if s.Expected == 0 {
		s.Expected = len(s.Runs)
	}
	slices.SortFunc(s.Runs, func(a, b model.Run) int { return cmp.Compare(a.ID, b.ID) })
	if s.Collected == "" {
		s.Collected = s.Runs[0].Created
	}
	for ri := range s.Runs {
		r := &s.Runs[ri]
		r.Workflow = Label(r.Workflow)
		r.Actor = Label(r.Actor)
		r.Branch = Label(r.Branch)
		r.Head = Label(r.Head)
		r.Event = Label(r.Event)
		r.Config = Workflow(r.YAML)
		r.YAML = ""
		slices.SortFunc(r.History, func(a, b model.Attempt) int { return cmp.Compare(a.Number, b.Number) })
		for ai := range r.History {
			a := &r.History[ai]
			a.Actor = Label(a.Actor)
			a.Started = Label(a.Started)
			a.Archive = ""
			a.Revision = ""
			if a.Workflow != nil || a.Reconciliation != nil {
				return s, errors.New("import cannot assert API provenance")
			}
			a.InWindow = ""
			slices.SortFunc(a.Jobs, func(x, y model.Job) int { return cmp.Compare(x.ID, y.ID) })
			for ji := range a.Jobs {
				j := &a.Jobs[ji]
				if !slices.Contains([]string{"ok", "missing", "unknown", "expired", "denied"}, j.Status) {
					return s, fmt.Errorf("invalid log status on job %d", j.ID)
				}
				j.Start = Label(j.Start)
				j.End = Label(j.End)
				NormalizeJob(j)
			}
		}
	}
	return s, s.Validate()
}
