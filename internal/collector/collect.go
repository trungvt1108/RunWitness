package collector

import (
	"cmp"
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"io/fs"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"time"
)

type Options struct {
	Repo, Since, Until, Output string
	Timeout                    time.Duration
	AttemptSince, AttemptUntil string
	Lookback                   time.Duration
	Budget                     int
	Concurrency, MaxRuns       int
	Archive, Resume            bool
}
type actor struct{ Login string }
type runItem struct {
	Callees     []childRef `json:"referenced_workflows"`
	ID          int64
	Path, Event string
	Attempt     int    `json:"run_attempt"`
	Created     string `json:"created_at"`
	Started     string `json:"run_started_at"`
	Head        string `json:"head_sha"`
	Branch      string `json:"head_branch"`
	Actor       actor  `json:"triggering_actor"`
}
type stepItem struct {
	Number           int
	Name, Conclusion string
	Start            string `json:"started_at"`
	End              string `json:"completed_at"`
}
type jobItem struct {
	ID                       int64
	Run                      int64 `json:"run_id"`
	Attempt                  int   `json:"run_attempt"`
	Name, Conclusion, Status string
	Start                    string `json:"started_at"`
	End                      string `json:"completed_at"`
	Labels                   []string
	Steps                    []stepItem
}

func (c *client) json(ctx context.Context, path, loc string, v any) bool {
	data, status := c.get(ctx, path, loc, 8<<20)
	if status != "ok" {
		return false
	}
	if json.Unmarshal(data, v) != nil {
		c.issue(loc, "invalid_json")
		return false
	}
	return true
}
func pages[T any](ctx context.Context, c *client, path, filter, loc, field string, maxItems int, key func(T) int64) ([]T, int) {
	var items []T
	seen := map[int64]bool{}
	expected := -1
	for page := 1; page <= 100; page++ {
		var raw map[string]json.RawMessage
		if !c.json(ctx, fmt.Sprintf("%s?per_page=100&page=%d%s", path, page, filter), loc, &raw) {
			break
		}
		var count *int
		var values []T
		if json.Unmarshal(raw["total_count"], &count) != nil || count == nil || *count < 0 || *count > 100000000 || json.Unmarshal(raw[field], &values) != nil || values == nil {
			c.issue(loc, "partial_response")
			break
		}
		if expected < 0 {
			expected = *count
		} else if expected != *count {
			c.issue(loc, "inventory_changed")
		}
		for _, v := range values {
			id := key(v)
			if id <= 0 || seen[id] {
				c.issue(loc, "duplicate_or_invalid_id")
				continue
			}
			if len(items) == maxItems {
				c.issue(loc, "result_limit")
				break
			}
			seen[id] = true
			items = append(items, v)
		}
		if len(items) >= expected || len(values) < 100 || len(items) >= maxItems {
			break
		}
	}
	if len(items) != expected {
		c.issue(loc, "partial_pagination")
	}
	if filter != "" && len(items) >= 1000 {
		c.issue(loc, "search_cap")
	}
	slices.SortFunc(items, func(x, y T) int { return cmp.Compare(key(x), key(y)) })
	return items, expected
}
func (c *client) workflow(ctx context.Context, r model.Run, loc string) model.Config {
	path := r.Workflow
	if !model.SHA.MatchString(r.Head) || !strings.HasPrefix(path, ".github/workflows/") || !fs.ValidPath(path) || strings.ContainsAny(path, "\\?#%") {
		c.issue(loc, "unknown_revision")
		return model.Config{Status: "missing_workflow"}
	}
	var raw struct{ Content, Encoding string }
	if !c.json(ctx, "/contents/.github/workflows/"+url.PathEscape(strings.TrimPrefix(path, ".github/workflows/"))+"?ref="+r.Head, loc, &raw) {
		return model.Config{Status: "missing_workflow"}
	}
	data, e := base64.StdEncoding.DecodeString(raw.Content)
	if e != nil || raw.Encoding != "base64" {
		return model.Config{Status: "parser_failure"}
	}
	cfg := parser.Workflow(string(data))
	// head_sha can identify a merge or another repository rather than the workflow revision.
	if r.Event != "push" && r.Event != "workflow_dispatch" && r.Event != "schedule" {
		cfg.Status = "uncertain_revision"
	}
	return cfg
}
func (c *client) job(ctx context.Context, x jobItem, loc string) model.Job {
	j := model.Job{ID: x.ID, StatusAPI: parser.Label(x.Status), Conclusion: x.Conclusion, Start: parser.Label(x.Start), End: parser.Label(x.End), Name: x.Name, Runner: "unknown", Status: "unknown"}
	if slices.Contains(x.Labels, "self-hosted") {
		j.Runner = "self-hosted"
	} else if slices.Contains(x.Labels, "ubuntu-latest") || slices.Contains(x.Labels, "windows-latest") {
		j.Runner = "hosted-label"
	}
	seen := map[int]bool{}
	for _, st := range x.Steps {
		if seen[st.Number] || st.Number < 1 || len(j.Steps) >= 1000 {
			c.issue(loc, "invalid_step")
			continue
		}
		seen[st.Number] = true
		j.Steps = append(j.Steps, model.Step{Number: st.Number, Name: st.Name, Conclusion: st.Conclusion, Start: st.Start, End: st.End})
	}
	if j.Conclusion != "skipped" {
		b, status := c.get(ctx, fmt.Sprintf("/actions/jobs/%d/logs", x.ID), loc+"/logs", 16<<20)
		switch status {
		case "ok":
			j.Status = "ok"
			j.Log = string(b)
		case "http_401", "http_403":
			j.Status = "denied"
		case "http_404", "http_410":
			j.Status = "unavailable"
		}
	}
	parser.NormalizeJob(&j)
	return j
}
func (c *client) collectRun(ctx context.Context, x runItem, o Options) model.Run {
	r := model.Run{ID: x.ID, Workflow: parser.Label(x.Path), Attempts: x.Attempt, Created: x.Created, Event: parser.Label(x.Event), Actor: parser.Label(x.Actor.Login), Branch: parser.Label(x.Branch), Head: parser.Label(x.Head)}
	base := fmt.Sprintf("/actions/runs/%d", x.ID)
	r.Config = c.workflow(ctx, r, base+"/workflow")
	seenJobs := map[int64]bool{}
	for n := 1; n <= r.Attempts && ctx.Err() == nil && !c.atLimit(); n++ {
		path := fmt.Sprintf("%s/attempts/%d", base, n)
		var meta runItem
		a := model.Attempt{Number: n}
		ok := c.json(ctx, path, path, &meta)
		if !ok && r.Attempts > 1 {
			c.issue(path, "missing_attempt_identity")
			continue
		}
		if ok && (meta.ID != x.ID || meta.Attempt != n || meta.Head != x.Head || meta.Path != "" && meta.Path != x.Path) {
			c.issue(path, "attempt_mismatch")
			continue
		}
		if ok {
			a.Actor = parser.Label(meta.Actor.Login)
			a.Started = parser.Label(meta.Started)
			if r.Config.Status == "ok" {
				a.Revision = meta.Head
			} else if len(meta.Callees) > 0 && (r.Config.Status == "unsupported_workflow" || r.Config.Status == "reusable_call") {
				if expanded, err := c.resolveChildren(ctx, r, o.Repo, meta.Callees, path); err == nil {
					a.Workflow = expanded
					a.Revision = meta.Head
				} else {
					c.issue(path, "caller_revision_unverified")
				}
			}
		}
		a.InWindow = o.window(a.Started)
		if a.InWindow == "UNKNOWN" {
			c.issue(path, "missing_attempt_time")
		}
		if a.InWindow == "BEFORE" || a.InWindow == "AFTER" {
			r.History = append(r.History, a)
			continue
		}
		jobs, total := pages(ctx, c, path+"/jobs", "", path+"/jobs", "jobs", 10000, func(j jobItem) int64 { return j.ID })
		if !ok && total < 0 {
			continue
		}
		a.Expected = total
		active := 0
		for _, j := range jobs {
			if ctx.Err() != nil || c.atLimit() {
				break
			}
			if seenJobs[j.ID] || j.Run != x.ID || (j.Attempt != n && (x.Attempt > 1 || j.Attempt != 0)) {
				c.issue(path, "job_mismatch")
				continue
			}
			seenJobs[j.ID] = true
			if j.Conclusion != "skipped" {
				active++
			}
			a.Jobs = append(a.Jobs, c.job(ctx, j, fmt.Sprintf("%s/jobs/%d", path, j.ID)))
		}
		if o.Archive && active > 0 {
			b, status := c.get(ctx, path+"/logs", path+"/logs", 32<<20)
			if status == "ok" {
				a.Reconciliation = InspectArchive(r.ID, a, b)
				if archiveOK(b, active) && (a.Reconciliation.Native == "CORRELATED" || a.Reconciliation.Native == "COUNT_ONLY") {
					a.Archive = model.Digest(b)
					if a.Reconciliation.Native == "COUNT_ONLY" {
						c.issue(path, "archive_identity_unconfirmed")
					}
				} else {
					c.issue(path, "invalid_or_partial_archive")
				}
			}
		}
		if o.Archive && active > 0 && a.Reconciliation == nil {
			a.Reconciliation = InspectArchive(r.ID, a, nil)
			a.Reconciliation.Native = "UNAVAILABLE"
			a.Reconciliation.Historical = ""
		}
		r.History = append(r.History, a)
	}
	return r
}
func Collect(ctx context.Context, o Options) (model.Source, error) {
	token := os.Getenv("GH_TOKEN")
	if token == "" {
		token = os.Getenv("GITHUB_TOKEN")
	}
	c := &client{base: "https://api.github.com/repos/" + o.Repo, token: token, http: &http.Client{Timeout: 60 * time.Second, CheckRedirect: allowRedirect}}
	return c.collect(ctx, o)
}
func (c *client) collect(parent context.Context, o Options) (model.Source, error) {
	if err := o.ValidateBounds(); err != nil {
		return model.Source{}, err
	}
	c.budget = o.Budget
	ctx, cancel := context.WithTimeout(parent, o.Timeout)
	defer cancel()
	s := model.Source{Repo: o.Repo, Since: o.Since, Until: o.Until, Version: "1", Origin: "github", Collected: time.Now().UTC().Format(time.RFC3339), Expected: -1}
	from, to := o.inventory()
	s.Scope = &model.InventoryScope{Filter: "created", CreatedFrom: from, Limit: o.MaxRuns, Budget: o.Budget, VisibleOnly: true}
	if o.byAttempt() {
		s.Scope.Filter = "attempt_started"
		s.Since, s.Until = o.AttemptSince, o.AttemptUntil
		if from != "" {
			c.issue("runs", "bounded_lookback")
		}
	}
	output := filepath.Clean(o.Output)
	if _, e := os.Lstat(output); !os.IsNotExist(e) {
		return s, errors.New("destination already exists or is inaccessible")
	}
	cp := output + ".checkpoint"
	if !o.Resume {
		if os.MkdirAll(filepath.Dir(cp), 0700) != nil || os.Mkdir(cp, 0700) != nil {
			return s, errors.New("cannot create checkpoint, use --resume with a matching checkpoint or a new path")
		}
	}
	st, e := os.Lstat(cp)
	if e != nil || !st.IsDir() || st.Mode()&os.ModeSymlink != 0 {
		return s, errors.New("invalid checkpoint directory")
	}
	root, e := os.OpenRoot(cp)
	if e != nil {
		return s, errors.New("cannot open checkpoint")
	}
	defer func() { _ = root.Close() }()
	scope := model.Digest([]byte(fmt.Sprintf("%s|%s|%s|%t|%d|%s|%s|%s", o.Repo, from, to, o.Archive, o.MaxRuns, model.Version, o.AttemptSince, o.AttemptUntil)))
	if o.Resume {
		b, e := model.Read(filepath.Join(cp, "scope"), 128)
		if e != nil || string(b) != scope {
			return s, errors.New("checkpoint scope mismatch")
		}
	} else if root.WriteFile("scope", []byte(scope), 0600) != nil {
		return s, errors.New("cannot save scope")
	}
	var repo struct {
		ID   int64
		Name string `json:"full_name"`
	}
	if c.json(ctx, "", "repository", &repo) && strings.EqualFold(repo.Name, o.Repo) && repo.ID > 0 {
		s.RepoID = repo.ID
		list, total := pages(ctx, c, "/actions/runs", query(from, to), "runs", "workflow_runs", o.MaxRuns, func(r runItem) int64 { return r.ID })
		s.Expected = total
		ch := make(chan runItem)
		inventory := *s.Scope
		var wg sync.WaitGroup
		var mu sync.Mutex
		for range o.Concurrency {
			wg.Go(func() {
				for x := range ch {
					if ctx.Err() != nil || c.atLimit() {
						continue
					}
					if x.Attempt < 1 || x.Attempt > 1000 || model.Time(x.Created).IsZero() || !model.SHA.MatchString(x.Head) {
						c.issue("runs", "invalid_run")
						continue
					}
					name := fmt.Sprintf("%d-%d-%d.json", s.RepoID, x.ID, x.Attempt)
					var r model.Run
					if o.Resume {
						if _, e := root.Lstat(name); e == nil {
							b, e := model.Read(filepath.Join(cp, name), model.MaxFile)
							if e == nil && model.Decode(b, &r) == nil && r.ID == x.ID && r.Head == x.Head && r.Attempts == x.Attempt && r.Workflow == x.Path {
								check := sHeader(s.Repo, s.Collected, r)
								check.Scope = &inventory
								check.Since = s.Since
								check.Until = s.Until
								if check.Validate() == nil && complete(r, o.Archive) && r.Config.Status == "ok" && len(r.History) == r.Attempts {
									mu.Lock()
									s.Scope.ResumeHits++
									s.Runs = append(s.Runs, r)
									mu.Unlock()
									continue
								}
							}
							c.issue("runs", "invalid_checkpoint")
						}
					}
					r = c.collectRun(ctx, x, o)
					if ctx.Err() != nil {
						continue
					}
					mu.Lock()
					s.Runs = append(s.Runs, r)
					mu.Unlock()
					if len(r.History) == r.Attempts && r.Config.Status == "ok" && complete(r, o.Archive) && c.cleanRun(r.ID) {
						b, _ := json.Marshal(r)
						tmp := name + ".partial"
						f, e := root.OpenFile(tmp, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
						if e == nil {
							_, e = f.Write(b)
							ce := f.Close()
							if e == nil {
								e = ce
							}
							if e == nil {
								e = root.Rename(tmp, name)
							}
						}
						if e != nil {
							c.issue("checkpoint", "checkpoint_write_failure")
						}
					}
				}
			})
		}
		for _, x := range list {
			ch <- x
		}
		close(ch)
		wg.Wait()
	} else {
		c.issue("repository", "repository_unavailable")
	}
	if c.exhausted {
		c.issue("runs", "request_budget")
	}
	if ctx.Err() != nil {
		c.issue("runs", "interrupted")
	}
	slices.SortFunc(s.Runs, func(a, b model.Run) int { return cmp.Compare(a.ID, b.ID) })
	slices.SortFunc(c.issues, func(a, b model.Issue) int {
		return cmp.Or(strings.Compare(a.Locator, b.Locator), strings.Compare(a.Kind, b.Kind))
	})
	s.Issues = c.issues
	s.Requests = c.requests
	s.Scope.Exhausted = c.exhausted
	if ctx.Err() != nil {
		b, _ := json.Marshal(s)
		if root.WriteFile("interrupted-"+model.Digest(b)[:16]+".json", b, 0600) != nil {
			return s, errors.New("interrupted, checkpoint ledger write failed")
		}
		return s, errors.New("interrupted, ledger saved in checkpoint directory, retry with --resume")
	}
	return s, s.Validate()
}
func sHeader(repo, collected string, r model.Run) model.Source {
	return model.Source{Repo: repo, Collected: collected, Origin: "github", Version: "1", Runs: []model.Run{r}}
}
func complete(r model.Run, archive bool) bool {
	for _, a := range r.History {
		if a.InWindow == "BEFORE" || a.InWindow == "AFTER" {
			continue
		}
		if model.Time(a.Started).IsZero() || a.Expected != len(a.Jobs) || archive && a.Archive == "" {
			return false
		}
		for _, j := range a.Jobs {
			if j.StatusAPI != "" && j.StatusAPI != "completed" || j.Conclusion == "" || j.Status != "ok" && j.Conclusion != "skipped" {
				return false
			}
		}
	}
	return true
}
func (c *client) cleanRun(id int64) bool {
	c.mu.Lock()
	defer c.mu.Unlock()
	prefix := fmt.Sprintf("/actions/runs/%d/", id)
	for _, issue := range c.issues {
		if !issue.Recovered && (strings.HasPrefix(issue.Locator, prefix) || strings.HasPrefix(issue.Locator, "/actions/jobs/")) {
			return false
		}
	}
	return true
}
func (o Options) byAttempt() bool { return o.AttemptSince != "" || o.AttemptUntil != "" }

// ValidateBounds rejects mixed time domains and invalid request limits.
func (o Options) ValidateBounds() error {
	if o.Budget < 0 || o.Budget > 100000 || o.Lookback < 0 || o.Lookback > 0 && o.AttemptSince == "" {
		return errors.New("set --attempt-since for a positive --lookback and use a budget up to 100000")
	}
	if !o.byAttempt() {
		return nil
	}
	start, end := model.Time(o.AttemptSince), model.Time(o.AttemptUntil)
	if o.Since != "" || o.Until != "" || o.AttemptSince != "" && start.IsZero() || o.AttemptUntil != "" && (end.IsZero() || start.After(end)) {
		return errors.New("use separate created or attempt bounds in increasing RFC3339 order")
	}
	return nil
}
func (o Options) inventory() (string, string) {
	if !o.byAttempt() {
		return o.Since, o.Until
	}
	from := ""
	if o.Lookback > 0 {
		from = model.Time(o.AttemptSince).Add(-o.Lookback).UTC().Format(time.RFC3339)
	}
	return from, o.AttemptUntil
}
func (o Options) window(started string) string {
	if !o.byAttempt() {
		return ""
	}
	t := model.Time(started)
	if t.IsZero() {
		return "UNKNOWN"
	}
	if t.Before(model.Time(o.AttemptSince)) {
		return "BEFORE"
	}
	if o.AttemptUntil != "" && t.After(model.Time(o.AttemptUntil)) {
		return "AFTER"
	}
	return "IN_SCOPE"
}
func (c *client) atLimit() bool {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.exhausted
}
