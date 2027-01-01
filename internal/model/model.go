// Package model defines the v1 projections retained after collection.
package model

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"regexp"
	"slices"
	"strings"
	"time"
	"unicode/utf8"
)

const Version = "0.1.0-beta.1"
const MaxFile = 64 << 20

var RepoRE = regexp.MustCompile(`^[a-zA-Z0-9][a-zA-Z0-9-]{0,38}/[a-zA-Z0-9_.-]{1,100}$`)
var ActionRE = regexp.MustCompile(`^[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+(/[a-zA-Z0-9_.-]+)*@[a-zA-Z0-9._/+~-]+$`)
var SHA = regexp.MustCompile(`^[0-9a-f]{40}$`)
var Hex = regexp.MustCompile(`^[0-9a-f]{64}$`)
var ID = regexp.MustCompile(`^[a-zA-Z0-9._-]{1,100}$`)

func Digest(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }
func Read(path string, max int64) ([]byte, error) {
	st, e := os.Lstat(path)
	if e != nil || !st.Mode().IsRegular() || st.Size() > max {
		return nil, errors.New("missing, unsafe or oversized file")
	}
	f, e := os.Open(path)
	if e != nil {
		return nil, e
	}
	defer func() { _ = f.Close() }()
	opened, e := f.Stat()
	if e != nil || !opened.Mode().IsRegular() || !os.SameFile(st, opened) || opened.Size() > max {
		return nil, errors.New("file changed while opening")
	}
	b, e := io.ReadAll(io.LimitReader(f, max+1))
	if e != nil || int64(len(b)) > max {
		return nil, errors.New("read failed or exceeds limit")
	}
	after, e := f.Stat()
	if e != nil || !os.SameFile(opened, after) || opened.Size() != after.Size() || !opened.ModTime().Equal(after.ModTime()) || int64(len(b)) != after.Size() {
		return nil, errors.New("file changed while reading")
	}
	return b, nil
}

// Protect strict inputs against duplicate object keys and deep nesting.
func Decode(b []byte, out any) error {
	if len(b) == 0 || len(b) > MaxFile || !utf8.Valid(b) {
		return errors.New("invalid input size or encoding")
	}
	d := json.NewDecoder(bytes.NewReader(b))
	d.UseNumber()
	var walk func(int) bool
	walk = func(depth int) bool {
		if depth > 32 {
			return false
		}
		t, e := d.Token()
		if e != nil {
			return false
		}
		if t != json.Delim('{') && t != json.Delim('[') {
			return true
		}
		seen := map[string]bool{}
		for d.More() {
			if t == json.Delim('{') {
				k, e := d.Token()
				s, ok := k.(string)
				s = strings.ToLower(s)
				if !ok || e != nil || seen[s] {
					return false
				}
				seen[s] = true
			}
			if !walk(depth + 1) {
				return false
			}
		}
		_, e = d.Token()
		return e == nil
	}
	if !walk(0) {
		return errors.New("duplicate fields or malformed JSON")
	}
	d = json.NewDecoder(bytes.NewReader(b))
	d.DisallowUnknownFields()
	if d.Decode(out) != nil || d.Decode(new(any)) != io.EOF {
		return errors.New("invalid JSON schema or trailing content")
	}
	return nil
}

type Source struct {
	Scope *InventoryScope `json:"scope,omitempty"`

	Version   string  `json:"version"`
	Repo      string  `json:"repo"`
	RepoID    int64   `json:"repo_id,omitempty"`
	Origin    string  `json:"origin"`
	Collected string  `json:"collected"`
	Since     string  `json:"since,omitempty"`
	Until     string  `json:"until,omitempty"`
	Expected  int     `json:"expected_runs"`
	Runs      []Run   `json:"runs"`
	Issues    []Issue `json:"issues,omitempty"`
	Requests  int     `json:"requests"`
}
type InventoryScope struct {
	Filter      string `json:"filter"`
	CreatedFrom string `json:"created_from,omitempty"`
	Limit       int    `json:"limit"`
	Budget      int    `json:"budget"`
	Exhausted   bool   `json:"exhausted"`
	VisibleOnly bool   `json:"visible_only"`
	ResumeHits  int    `json:"resume_hits"`
}
type Issue struct {
	Kind      string `json:"kind"`
	Locator   string `json:"locator"`
	Recovered bool   `json:"recovered,omitempty"`
}
type Run struct {
	ID       int64     `json:"id"`
	Attempts int       `json:"attempts"`
	Workflow string    `json:"workflow"`
	Created  string    `json:"created"`
	Event    string    `json:"event,omitempty"`
	Branch   string    `json:"branch,omitempty"`
	Actor    string    `json:"actor,omitempty"`
	Head     string    `json:"head,omitempty"`
	YAML     string    `json:"yaml,omitempty"`
	Config   Config    `json:"config"`
	History  []Attempt `json:"history"`
}
type Config struct {
	Digest      string       `json:"digest"`
	Status      string       `json:"status"`
	Permissions []string     `json:"permissions,omitempty"`
	Jobs        []Definition `json:"jobs,omitempty"`
	Secrets     []string     `json:"secret_names,omitempty"`
}
type Definition struct {
	Calls       string   `json:"calls,omitempty"`
	Parent      string   `json:"call_chain,omitempty"`
	ChildDigest string   `json:"call_digest,omitempty"`
	Key         string   `json:"key"`
	Name        string   `json:"name"`
	Uses        []Use    `json:"uses"`
	Permissions []string `json:"permissions,omitempty"`
	Environment string   `json:"environment,omitempty"`
	Runner      string   `json:"runner,omitempty"`
	Deployment  bool     `json:"deployment"`
	Publication bool     `json:"publication"`
}
type Use struct {
	Action string `json:"action"`
	Name   string `json:"name,omitempty"`
}
type Attempt struct {
	Workflow       *Config        `json:"workflow_projection,omitempty"`
	Reconciliation *ArchiveLedger `json:"archive_inventory,omitempty"`
	Revision       string         `json:"workflow_revision,omitempty"`
	InWindow       string         `json:"window,omitempty"`

	Number   int    `json:"number"`
	Expected int    `json:"expected_jobs"`
	Jobs     []Job  `json:"jobs"`
	Actor    string `json:"actor,omitempty"`
	Started  string `json:"started,omitempty"`
	Archive  string `json:"archive,omitempty"`
}
type ArchiveLedger struct {
	Origin     string       `json:"origin"`
	Native     string       `json:"native"`
	Historical string       `json:"retained,omitempty"`
	Census     string       `json:"recovery"`
	Expected   int          `json:"expected"`
	Observed   int          `json:"observed"`
	Members    []string     `json:"root_log_digests"`
	Receipts   []LogReceipt `json:"receipts"`
}
type LogReceipt struct {
	Run     int64  `json:"run"`
	Attempt int    `json:"attempt"`
	Job     int64  `json:"job"`
	Locator string `json:"locator"`
	Status  string `json:"status"`
	Digest  string `json:"digest,omitempty"`
}
type Job struct {
	StatusAPI    string `json:"status,omitempty"`
	CancelSource string `json:"cancellation_cause,omitempty"`

	ID         int64   `json:"id"`
	Name       string  `json:"name"`
	Conclusion string  `json:"conclusion"`
	Start      string  `json:"start,omitempty"`
	End        string  `json:"end,omitempty"`
	Runner     string  `json:"runner,omitempty"`
	Steps      []Step  `json:"steps"`
	Log        string  `json:"log,omitempty"`
	Status     string  `json:"log_status"`
	Digest     string  `json:"digest,omitempty"`
	Groups     int     `json:"run_groups,omitempty"`
	Events     []Event `json:"events,omitempty"`
}
type Step struct {
	Number     int    `json:"number"`
	Name       string `json:"name"`
	Conclusion string `json:"conclusion"`
	Start      string `json:"start,omitempty"`
	End        string `json:"end,omitempty"`
}
type Event struct {
	Ordinal int    `json:"ordinal,omitempty"`
	Line    int    `json:"line"`
	Time    string `json:"time"`
	Kind    string `json:"kind"`
	Action  string `json:"action"`
	SHA     string `json:"sha,omitempty"`
}

func ValidRepo(s string) bool {
	return RepoRE.MatchString(s) && !strings.HasSuffix(s, "/.") && !strings.HasSuffix(s, "/..")
}
func Time(s string) time.Time { t, _ := time.Parse(time.RFC3339Nano, s); return t }
func (s Source) Validate() error {
	if s.Version != "1" || !ValidRepo(s.Repo) || Time(s.Collected).IsZero() || !slices.Contains([]string{"synthetic", "github", "import"}, s.Origin) || s.Expected < -1 || s.Expected > 100000000 || len(s.Runs) > 10000 {
		return errors.New("invalid scope")
	}
	if f := s.Scope; f != nil {
		if !slices.Contains([]string{"created", "attempt_started"}, f.Filter) || f.Budget < 0 || f.Budget > 100000 || f.Budget > 0 && s.Requests > f.Budget || f.Limit < 1 || f.Limit > 10000 || len(s.Runs) > f.Limit || f.ResumeHits < 0 || f.ResumeHits > len(s.Runs) {
			return errors.New("inconsistent collection limits")
		}
	}
	seen := map[int64]bool{}
	var attempts int
	var work int64
	var population int
	for _, r := range s.Runs {
		if seen[r.ID] || r.ID <= 0 || r.Attempts < 1 || r.Attempts > 1000 || Time(r.Created).IsZero() || r.YAML != "" || r.Config.Status == "" || r.Config.Status == "ok" && !Hex.MatchString(r.Config.Digest) {
			return errors.New("invalid or duplicate run")
		}
		seen[r.ID] = true
		declarations := 0
		for _, d := range r.Config.Jobs {
			declarations += len(d.Uses)
			for _, u := range d.Uses {
				if len(u.Action) > 256 || !ActionRE.MatchString(u.Action) {
					return errors.New("invalid workflow projection")
				}
			}
		}
		if declarations > 4096 || len(r.Config.Jobs) > 512 || r.Config.Status == "ok" && len(r.Config.Jobs) == 0 {
			return errors.New("invalid workflow population")
		}
		attempts += r.Attempts
		if attempts > 100000 {
			return errors.New("attempt limit")
		}
		an := map[int]bool{}
		for _, a := range r.History {
			if a.Number < 1 || a.Number > r.Attempts || an[a.Number] || a.Expected < -1 || a.Expected > 1000000 {
				return errors.New("invalid or duplicate attempt")
			}
			if a.Revision != "" && a.Revision != r.Head {
				return errors.New("workflow revision mismatch")
			}
			if s.Scope != nil && s.Scope.Filter == "attempt_started" {
				t := Time(a.Started)
				expected := "IN_SCOPE"
				switch {
				case t.IsZero():
					expected = "UNKNOWN"
				case t.Before(Time(s.Since)):
					expected = "BEFORE"
				case s.Until != "" && t.After(Time(s.Until)):
					expected = "AFTER"
				}
				if a.InWindow != expected || (expected == "BEFORE" || expected == "AFTER") && len(a.Jobs) > 0 {
					return errors.New("inconsistent attempt window")
				}
			} else if a.InWindow != "" {
				return errors.New("attempt filter unavailable")
			}
			if a.Workflow != nil {
				if a.Revision == "" || len(a.Workflow.Jobs) > 512 || a.Workflow.Status != "ok" || !Hex.MatchString(a.Workflow.Digest) {
					return errors.New("invalid immutable child projection")
				}
				for _, def := range a.Workflow.Jobs {
					if (def.Parent != "" && !Hex.MatchString(def.ChildDigest)) || len(def.Parent) > 2048 {
						return errors.New("invalid call lineage")
					}
					for _, u := range def.Uses {
						declarations++
						if declarations > 4096 || len(u.Action) > 256 || !ActionRE.MatchString(u.Action) {
							return errors.New("invalid child declaration")
						}
					}
				}
			}
			an[a.Number] = true
			jobs := map[int64]bool{}
			for _, j := range a.Jobs {
				if j.Groups < 0 || j.Groups > 16000000 || j.ID <= 0 || jobs[j.ID] || j.Log != "" || j.Status == "" || j.Status == "ok" && !Hex.MatchString(j.Digest) || len(j.Steps) > 1000 || len(j.Events) > 10000 {
					return errors.New("invalid or duplicate job")
				}
				jobs[j.ID] = true
				if len(j.Events) > 0 && !slices.Contains([]string{"ok", "unsupported_log", "parser_failure"}, j.Status) {
					return errors.New("events without a log")
				}
				population += 1 + declarations + len(j.Events)
				work += int64(1+declarations+len(j.Events)) * int64(1+len(j.Steps)+len(j.Events))
				if work > 12000000 || population > 60000 || len(j.Name) > 256 {
					return errors.New("case complexity limit, narrow the scope")
				}
				steps := map[int]bool{}
				for _, st := range j.Steps {
					if st.Number <= 0 || steps[st.Number] {
						return fmt.Errorf("invalid or duplicate step in job %d", j.ID)
					}
					steps[st.Number] = true
				}
				lines := map[int]bool{}
				for _, ev := range j.Events {
					if ev.Ordinal < 0 || ev.Ordinal > j.Groups || lines[ev.Line] || ev.Line <= 0 || Time(ev.Time).IsZero() || len(ev.Action) > 256 || !ActionRE.MatchString(ev.Action) || ((ev.Kind != "group" || ev.SHA != "") && (ev.Kind != "resolve" || !SHA.MatchString(ev.SHA))) {
						return errors.New("invalid or duplicate event")
					}
					lines[ev.Line] = true
				}
			}
		}
	}
	return nil
}
