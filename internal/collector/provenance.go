package collector

import (
	"archive/zip"
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"net/url"
	"strings"

	"github.com/trungvt1108/RunWitness/internal/model"
)

type childRef struct{ Path, SHA string }

// The attempt's own reference inventory corroborates the local declaration.
// No remote content API lookup or resolution of a moving ref is allowed.
func (c *client) resolveChildren(ctx context.Context, root model.Run, repo string, refs []childRef, loc string) (*model.Config, error) {
	return expand(root, repo, refs, func(cp model.Run) model.Config {
		return c.workflow(ctx, cp, loc+"/workflows/"+url.PathEscape(cp.Workflow))
	})
}

// LocalChild reconstructs an immutable local edge with a separately established historical revision.
func LocalChild(root model.Run, repo, file, sha string, cfg model.Config) (*model.Config, error) {
	return expand(root, repo, []childRef{{Path: repo + "/" + file + "@" + sha, SHA: sha}}, func(cp model.Run) model.Config {
		if cp.Workflow != file || cp.Head != sha {
			return model.Config{Status: "unverified"}
		}
		return cfg
	})
}
func expand(root model.Run, repo string, refs []childRef, load func(model.Run) model.Config) (*model.Config, error) {

	failed := errors.New("incomplete historical call graph")
	if root.Event != "push" && root.Event != "workflow_dispatch" && root.Event != "schedule" {
		return nil, failed
	}
	if len(refs) == 0 || len(refs) > 32 || !model.SHA.MatchString(root.Head) {
		return nil, failed
	}
	chain := map[string]string{}
	for _, ref := range refs {
		key, _, _ := strings.Cut(ref.Path, "@")
		origin, file, ok := strings.Cut(key, "/.github/workflows/")
		if !ok || !strings.EqualFold(origin, repo) || !fs.ValidPath(file) || strings.ContainsAny(file, "/\\?#%") || ref.SHA != root.Head {
			return nil, failed
		}
		chain["./.github/workflows/"+file] = ref.SHA
	}
	type branch struct {
		cfg    model.Config
		prefix string
		depth  int
	}
	frontier := []branch{{cfg: root.Config}}
	fetched := map[string]model.Config{}
	combined := model.Config{Status: "ok", Digest: root.Config.Digest}
	for len(frontier) > 0 {
		cur := frontier[0]
		frontier = frontier[1:]
		if cur.depth > 4 {
			return nil, failed
		}
		for _, d := range cur.cfg.Jobs {
			label := d.Name
			if label == "" {
				label = d.Key
			}
			if strings.ContainsAny(label, "/$") || label == "[redacted]" || label == "" || len(combined.Jobs)+len(frontier) >= 512 {
				return nil, failed
			}
			if d.Calls == "" {
				if cur.depth > 0 {
					d.Parent = cur.prefix
					d.ChildDigest = cur.cfg.Digest
					d.Name = cur.prefix + label
				}
				if len(d.Name) > 256 {
					return nil, failed
				}
				combined.Jobs = append(combined.Jobs, d)
				continue
			}
			if chain[d.Calls] != root.Head {
				return nil, failed
			}
			child, ok := fetched[d.Calls]
			if !ok {
				cp := root
				cp.Workflow = strings.TrimPrefix(d.Calls, "./")
				child = load(cp)
				if child.Status != "ok" && child.Status != "reusable_call" {
					return nil, failed
				}
				fetched[d.Calls] = child
			}
			frontier = append(frontier, branch{child, cur.prefix + label + " / ", cur.depth + 1})
		}
	}
	if len(fetched) == 0 || len(fetched) != len(chain) || len(combined.Jobs) == 0 {
		return nil, failed
	}
	return &combined, nil
}

// InspectArchive correlates a retained attempt ZIP without reading another attempt.
func InspectArchive(run int64, a model.Attempt, body []byte) *model.ArchiveLedger {
	t := &model.ArchiveLedger{Origin: fmt.Sprintf("/actions/runs/%d/attempts/%d/logs", run, a.Number), Native: "UNKNOWN", Census: "UNKNOWN_INVENTORY", Historical: model.Digest(body)}
	for _, j := range a.Jobs {
		if j.Conclusion == "skipped" {
			continue
		}
		t.Expected++
		t.Receipts = append(t.Receipts, model.LogReceipt{Run: run, Attempt: a.Number, Job: j.ID, Locator: fmt.Sprintf("/actions/jobs/%d/logs", j.ID), Digest: j.Digest, Status: j.Status})
	}
	if a.Expected >= 0 && len(a.Jobs) == a.Expected {
		t.Census = "OPEN"
		if a.Expected > 0 {
			t.Census = "AVAILABLE_BY_JOB"
			for _, w := range t.Receipts {
				if w.Status != "ok" || w.Digest == "" {
					t.Census = "PARTIAL"
					break
				}
			}
		}
	}
	if !archiveOK(body, 1) {
		t.Native = "UNREADABLE"
		return t
	}
	archive, err := zip.NewReader(bytes.NewReader(body), int64(len(body)))
	if err != nil {
		return t
	}
	for _, m := range archive.File {
		if strings.Contains(m.Name, "/") || !strings.HasSuffix(m.Name, ".txt") {
			continue
		}
		payload, err := m.Open()
		if err != nil {
			return t
		}
		raw, err := io.ReadAll(io.LimitReader(payload, 16<<20+1))
		closeErr := payload.Close()
		if err != nil || closeErr != nil || len(raw) > 16<<20 {
			return t
		}
		t.Members = append(t.Members, model.Digest(raw))
		t.Observed++
	}
	if t.Census == "UNKNOWN_INVENTORY" {
		return t
	}
	t.Native = "PARTIAL"
	if t.Observed == t.Expected {
		// Matching file counts alone cannot authenticate the job mapping.
		t.Native = "COUNT_ONLY"
		names := map[string]int{}
		for _, d := range t.Members {
			names[d]++
		}
		for _, w := range t.Receipts {
			if w.Digest == "" || names[w.Digest] != 1 {
				return t
			}
			names[w.Digest]--
		}
		t.Native = "CORRELATED"
	}
	return t
}
