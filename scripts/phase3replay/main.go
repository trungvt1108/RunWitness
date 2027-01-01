// Command phase3replay compares the retained projection and separately pinned metadata.
// Both outputs are new derived research bundles with explicit provenance limits.
package main

import (
	"encoding/json"
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/collector"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"log"
	"os"
	"path/filepath"
	"slices"
)

type parent struct {
	Parent     int64
	Attempt    int
	Path, Head string
	Callee     *struct {
		Path, SHA string
		Hash      string `json:"content_sha256"`
	}
	Roots   map[string]string `json:"roots"`
	Archive string            `json:"archive_sha"`
	Jobs    []struct {
		ID, Parent int64
		Listed     int
		Unchanged  bool
		Digest     string
	}
}

func must(e error) {
	if e != nil {
		log.Fatal(e)
	}
}
func load(p string) []byte { b, e := os.ReadFile(p); must(e); return b }
func main() {
	if len(os.Args) != 2 {
		log.Fatal("supply output parent")
	}
	live := "benchmarks/phase2/v2/live/case"
	if model.Digest(load(live+"/manifest.json")) != "ccc7f7c76d8589e340b4bfead93e5b09c359fde88980fbd992d152747d7a9ebe" {
		log.Fatal("untrusted parent")
	}
	var index struct{ Files map[string]string }
	must(json.Unmarshal(load(live+"/manifest.json"), &index))
	for _, file := range []string{"source.json", "incident.json"} {
		if model.Digest(load(live+"/"+file)) != index.Files[file] {
			log.Fatal("modified observation")
		}
	}
	var s model.Source
	var p incidents.Pack
	must(model.Decode(load(live+"/source.json"), &s))
	must(model.Decode(load(live+"/incident.json"), &p))
	must(s.Validate())
	must(p.Validate())
	dir := os.Args[1]
	save := func(key string) {
		z, err := bundle.Save(filepath.Join(dir, key), s, p)
		must(err)
		fmt.Println(key, z.Digest, z.Report.Decision, len(z.Report.Gaps))
	}
	save("literal")
	var meta []parent
	must(json.Unmarshal(load("benchmarks/phase3/historical.json"), &meta))
	dirWorkflows := "benchmarks/phase3/workflows/"
	for ri := range s.Runs {
		run := &s.Runs[ri]
		for _, x := range meta {
			if x.Parent != run.ID {
				continue
			}
			if x.Head != run.Head || x.Path != run.Workflow {
				log.Fatal("unmatched parent revision")
			}
			for ai := range run.History {
				a := &run.History[ai]
				if x.Attempt != a.Number {
					continue
				}
				for _, j := range x.Jobs {
					ok := false
					for _, job := range a.Jobs {
						if job.ID == j.ID && job.Digest == j.Digest && j.Unchanged && j.Parent == run.ID && j.Listed == a.Number {
							ok = true
						}
					}
					if !ok {
						log.Fatal("unconfirmed job endpoint")
					}
				}
				if child := x.Callee; child != nil {
					data := load(dirWorkflows + child.Path)
					if model.Digest(data) != child.Hash {
						log.Fatal("child body drift")
					}
					parentData := load(dirWorkflows + filepath.Base(x.Path))
					parentCfg := parser.Workflow(string(parentData))
					if run.Config.Digest != parentCfg.Digest {
						log.Fatal("caller digest mismatch")
					}
					run.Config = parentCfg
					cfg, err := collector.LocalChild(*run, s.Repo, ".github/workflows/"+child.Path, child.SHA, parser.Workflow(string(data)))
					must(err)
					a.Workflow = cfg
					a.Revision = child.SHA
				}
				if x.Archive != "" {
					if a.Archive != "" && a.Archive != x.Archive {
						fmt.Println("regenerated ZIP container differs", run.ID, a.Number)
					}
					rec := collector.InspectArchive(run.ID, *a, nil)
					rec.Historical = x.Archive
					rec.Native = "PARTIAL"
					for _, item := range meta {
						if item.Parent == x.Parent && item.Attempt == x.Attempt {
							for _, hash := range item.Roots {
								rec.Members = append(rec.Members, hash)
							}
						}
					}
					slices.Sort(rec.Members)
					rec.Observed = len(rec.Members)
					if rec.Observed == rec.Expected {
						rec.Native = "COUNT_ONLY"
					}
					a.Reconciliation = rec
				}
			}
		}
	}
	s.Origin = "import"

	save("enriched")
}
