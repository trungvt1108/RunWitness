// Package bundle publishes immutable snapshots and replays their projections.
package bundle

import (
	"bytes"
	"errors"
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/reporting"
	"os"
	"path/filepath"
	"slices"
)

type Manifest struct {
	Version  string            `json:"version"`
	Tool     string            `json:"tool"`
	Incident string            `json:"incident"`
	Files    map[string]string `json:"files"`
}
type Case struct {
	Source model.Source
	Pack   incidents.Pack
	Report analysis.Report
	Digest string
}

var names = []string{"source.json", "incident.json", "report.json", "report.html", "report.md"}

func material(s model.Source, p incidents.Pack, r analysis.Report) map[string][]byte {
	return map[string][]byte{"source.json": reporting.JSON(s), "incident.json": reporting.JSON(p), "report.json": reporting.JSON(r), "report.html": reporting.HTML(r), "report.md": reporting.Markdown(r)}
}
func Exclusive(path string, b []byte) error {
	f, e := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if e != nil {
		return errors.New("cannot create file exclusively")
	}
	if _, e = f.Write(b); e == nil {
		e = f.Sync()
	}
	ce := f.Close()
	if e == nil {
		e = ce
	}
	if e != nil {
		return errors.New("write failed")
	}
	return nil
}
func Save(dir string, s model.Source, p incidents.Pack) (Case, error) {
	var c Case
	if e := s.Validate(); e != nil {
		return c, e
	}
	if e := p.Validate(); e != nil {
		return c, e
	}
	dir = filepath.Clean(dir)
	if _, e := os.Lstat(dir); !os.IsNotExist(e) {
		return c, errors.New("output exists or inaccessible, choose a new directory")
	}
	parent := filepath.Dir(dir)
	if e := os.MkdirAll(parent, 0700); e != nil {
		return c, errors.New("cannot create parent")
	}
	tmp, e := os.MkdirTemp(parent, ".rw-")
	if e != nil {
		return c, errors.New("cannot stage bundle")
	}
	defer func() { _ = os.RemoveAll(tmp) }()
	c.Source = s
	c.Pack = p
	c.Report = analysis.Analyze(s, p)
	m := Manifest{"1", model.Version, p.ID, map[string]string{}}
	for name, b := range material(s, p, c.Report) {
		if len(b) > model.MaxFile {
			return Case{}, errors.New("bundle file too large, narrow time range")
		}
		if e = Exclusive(filepath.Join(tmp, name), b); e != nil {
			return Case{}, e
		}
		m.Files[name] = model.Digest(b)
	}
	b := reporting.JSON(m)
	c.Digest = model.Digest(b)
	if e = Exclusive(filepath.Join(tmp, "manifest.json"), b); e != nil {
		return Case{}, e
	}
	if e = os.Rename(tmp, dir); e != nil {
		return Case{}, errors.New("cannot publish bundle")
	}
	return c, nil
}
func Verify(dir, digest string, strict bool) (Case, error) {
	var c Case
	st, e := os.Lstat(dir)
	if e != nil || !st.IsDir() || st.Mode()&os.ModeSymlink != 0 {
		return c, errors.New("invalid bundle directory")
	}
	b, e := model.Read(filepath.Join(dir, "manifest.json"), 1<<20)
	if e != nil {
		return c, e
	}
	c.Digest = model.Digest(b)
	if digest != "" && digest != c.Digest {
		return c, errors.New("trusted manifest digest mismatch")
	}
	var m Manifest
	if model.Decode(b, &m) == nil && m.Tool != "" && m.Tool != model.Version {
		return c, errors.New("replay requires the original tool version. Use the matching archived CLI with a separately trusted digest")
	}
	if model.Decode(b, &m) != nil || m.Version != "1" || m.Tool != model.Version || len(m.Files) != len(names) {
		return c, errors.New("unsupported or invalid manifest")
	}
	if strict {
		entries, e := os.ReadDir(dir)
		if e != nil || len(entries) != len(names)+1 {
			return c, errors.New("unexpected or missing files")
		}
		for _, x := range entries {
			if x.Name() != "manifest.json" && !slices.Contains(names, x.Name()) {
				return c, errors.New("unexpected file")
			}
		}
	}
	data := map[string][]byte{}
	for _, name := range names {
		b, e := model.Read(filepath.Join(dir, name), model.MaxFile)
		if e != nil || m.Files[name] != model.Digest(b) {
			return c, fmt.Errorf("missing or altered %s", name)
		}
		data[name] = b
	}
	if model.Decode(data["source.json"], &c.Source) != nil || c.Source.Validate() != nil {
		return c, errors.New("invalid source hierarchy")
	}
	if model.Decode(data["incident.json"], &c.Pack) != nil || c.Pack.Validate() != nil || c.Pack.ID != m.Incident {
		return c, errors.New("invalid incident")
	}
	if model.Decode(data["report.json"], &c.Report) != nil || !consistent(c) {
		return c, errors.New("inconsistent report or evidence links")
	}
	replay := analysis.Analyze(c.Source, c.Pack)
	for name, b := range material(c.Source, c.Pack, replay) {
		if !bytes.Equal(b, data[name]) {
			return c, fmt.Errorf("replay differs in %s", name)
		}
	}
	return c, nil
}

// Invariants checked independently of the producer, including a positive witness.
func consistent(c Case) bool {
	r := c.Report
	seen := map[string]bool{}
	links := map[string]analysis.Evidence{}
	for _, v := range r.Evidence {
		if seen[v.ID] || v.ID == "" {
			return false
		}
		seen[v.ID] = true
		links[v.ID] = v
	}
	for _, f := range r.Findings {
		if seen[f.ID] || f.ID == "" || len(f.Evidence) == 0 {
			return false
		}
		seen[f.ID] = true
		kinds := map[string]bool{}
		for _, id := range append(slices.Clone(f.Evidence), f.Counter...) {
			v, ok := links[id]
			if !ok || v.Run != f.Run || v.Job != 0 && (v.Job != f.Job || v.Attempt != f.Attempt) {
				return false
			}
			if !slices.Contains(f.Counter, id) {
				kinds[v.Type] = true
			}
		}
		if f.Verdict == "KNOWN_BAD_EXECUTION" {
			component, ok := c.Pack.Lookup(f.Action)
			if !ok || !slices.Contains(component.SHAs, f.SHA) || f.Execution != "OBSERVED" || !kinds["resolve"] || !kinds["group"] || !kinds["step"] || !kinds["workflow"] {
				return false
			}
		}
	}
	if !consistentLeads(c.Report) {
		return false
	}
	count := 0
	for _, run := range c.Source.Runs {
		count += len(run.History)
	}
	return r.Coverage["inventory"].Observed == len(c.Source.Runs) && r.Coverage["attempts"].Observed == count
}

// Verify queue references independently before recomputing report material.
func consistentLeads(r analysis.Report) bool {
	findings := map[string]analysis.Finding{}
	gaps := map[string]analysis.Gap{}
	for _, f := range r.Findings {
		findings[f.ID] = f
	}
	for _, g := range r.Gaps {
		gaps[g.ID] = g
	}
	seen := map[string]bool{}
	for _, lead := range r.Leads {
		if lead.ID == "" || seen[lead.ID] || lead.Repo != r.Repo || len(lead.Findings) == 0 || len(lead.Evidence) == 0 {
			return false
		}
		seen[lead.ID] = true
		allowed := map[string]bool{}
		opposing := map[string]bool{}
		for _, id := range lead.Findings {
			f, ok := findings[id]
			if !ok || f.Run != lead.Run || f.Attempt != lead.Attempt || f.Job != lead.Job || f.Action != lead.Action || f.SHA != lead.SHA || lead.Step != 0 && (f.Step != lead.Step || f.Stage != lead.Stage) {
				return false
			}
			for _, ev := range f.Evidence {
				allowed[ev] = true
			}
			for _, ev := range f.Counter {
				opposing[ev] = true
			}
		}
		for _, id := range lead.Evidence {
			if !allowed[id] {
				return false
			}
		}
		for _, id := range lead.Counter {
			if !opposing[id] {
				return false
			}
		}
		for _, id := range lead.GapIDs {
			g, ok := gaps[id]
			if !ok || g.Run != 0 && g.Run != lead.Run || g.Attempt != 0 && g.Attempt != lead.Attempt || g.Job != 0 && g.Job != lead.Job || lead.Step != 0 && g.Step != 0 && g.Step != lead.Step {
				return false
			}
		}
	}
	return true
}
