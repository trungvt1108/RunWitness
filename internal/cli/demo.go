package cli

import (
	"errors"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"os"
	"path/filepath"
	"strings"
)

func demo(out string) (bundle.Case, error) {
	p, e := incidents.Load("synthetic")
	if e != nil {
		return bundle.Case{}, e
	}
	s := model.Source{Version: "1", Repo: "lab/example", Collected: "2025-01-02T00:00:00Z", Expected: 4, Origin: "synthetic"}
	for id := int64(1); id <= 4; id++ {
		r := model.Run{ID: id, Workflow: ".github/workflows/demo.yml", Created: "2025-01-01T00:00:00Z", Attempts: 1, Config: parser.Workflow("permissions: {contents: read}\njobs:\n  build:\n    steps:\n      - uses: lab/probe@v1\n  test:\n    steps:\n      - run: echo hi\n")}
		j := model.Job{ID: id * 100, Name: "build", Conclusion: "success", Status: "ok", StatusAPI: "completed", Start: r.Created, End: "2025-01-01T00:00:20Z", Steps: []model.Step{
			{Number: 1, Name: "Set up job", Conclusion: "success", Start: r.Created, End: "2025-01-01T00:00:10Z"},
			{Number: 2, Name: "Run lab/probe@v1", Conclusion: "success", Start: "2025-01-01T00:00:11Z", End: "2025-01-01T00:00:20Z"}}}
		j.Log = "2025-01-01T00:00:01Z Download action repository 'lab/probe@v1' (SHA:" + p.Components[0].SHAs[0] + ")\n"
		if id == 4 {
			j.Log += strings.ReplaceAll(j.Log, p.Components[0].SHAs[0], strings.Repeat("2", 40))
		}
		if id == 2 {
			j.Steps[1].Conclusion = "skipped"
			j.Steps[1].Start = ""
			j.Steps[1].End = ""
		} else {
			j.Log += "2025-01-01T00:00:13Z ##[group]Run lab/probe@v1\n"
		}
		if id == 3 {
			r.Config = parser.Workflow("jobs:\n  build:\n    steps:\n      - uses: lab/probe@v2\n")
			j.Steps[1].Name = "Run lab/probe@v2"
			j.Status = "missing"
			j.Log = ""
		}
		parser.NormalizeJob(&j)
		r.History = []model.Attempt{{Number: 1, Started: r.Created, Expected: 1, Jobs: []model.Job{j}}}
		if id == 1 {
			r.Attempts = 2
			k := model.Job{ID: 101, Name: "test", Conclusion: "success", Status: "ok", StatusAPI: "completed", Start: "2025-01-01T01:00:00Z", End: "2025-01-01T01:00:20Z", Log: "2025-01-01T01:00:00Z Current runner version: lab", Steps: []model.Step{{Number: 1, Name: "Set up job", Conclusion: "success", Start: "2025-01-01T01:00:00Z", End: "2025-01-01T01:00:10Z"}, {Number: 2, Name: "Run echo hi", Conclusion: "success", Start: "2025-01-01T01:00:11Z", End: "2025-01-01T01:00:20Z"}}}
			parser.NormalizeJob(&k)
			r.History = append(r.History, model.Attempt{Number: 2, Started: "2025-01-01T01:00:00Z", Expected: 1, Jobs: []model.Job{k}})
		}
		s.Runs = append(s.Runs, r)
	}
	// Only mutate an isolated temporary copy.
	tmp, e := os.MkdirTemp("", "rw-demo-")
	if e != nil {
		return bundle.Case{}, e
	}
	defer func() { _ = os.RemoveAll(tmp) }()
	d := filepath.Join(tmp, "test")
	c, e := bundle.Save(d, s, p)
	if e != nil {
		return c, e
	}
	if _, e = bundle.Verify(d, c.Digest, true); e != nil {
		return c, e
	}
	path := filepath.Join(d, "manifest.json")
	if e = os.WriteFile(path, []byte("{}"), 0600); e != nil {
		return c, e
	}
	if _, e = bundle.Verify(d, c.Digest, true); e == nil || e.Error() != "trusted manifest digest mismatch" {
		return c, errors.New("tamper check failed")
	}
	if out != "" {
		return bundle.Save(out, s, p)
	}
	return c, nil
}
