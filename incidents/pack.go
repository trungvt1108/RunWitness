// Package incidents loads pinned local definitions. No network updates occur.
package incidents

import (
	"embed"
	"errors"
	"github.com/trungvt1108/RunWitness/internal/model"
	"net/url"
	"slices"
	"strings"
	"time"
)

//go:embed *.json
var packs embed.FS

type Pack struct {
	Version     string      `json:"version"`
	ID          string      `json:"id"`
	Title       string      `json:"title"`
	Description string      `json:"description"`
	Components  []Component `json:"components"`
	Start       string      `json:"start"`
	End         string      `json:"end"`
	Advisories  []string    `json:"advisories"`
	Sources     []string    `json:"sources"`
	Verified    string      `json:"verified"`
	Confidence  string      `json:"confidence"`
	Limitations string      `json:"limitations"`
}
type Component struct {
	Path string   `json:"path,omitempty"`
	Repo string   `json:"repo"`
	SHAs []string `json:"shas"`
	Refs []string `json:"refs"`
}

func (p Pack) Validate() error {
	bad := errors.New("invalid incident definition")
	_, err := time.Parse(time.DateOnly, p.Verified)
	if err != nil || !model.ID.MatchString(p.ID) || p.Version != "1" || p.Title == "" || p.Description == "" || len(p.Components) == 0 || len(p.Sources) == 0 || p.Limitations == "" || !slices.Contains([]string{"limited", "verified"}, p.Confidence) {
		return bad
	}
	for _, t := range []string{p.Start, p.End} {
		if t != "" && (!strings.HasSuffix(t, "Z") || model.Time(t).IsZero()) {
			return bad
		}
	}
	if p.End != "" && model.Time(p.Start).After(model.Time(p.End)) {
		return bad
	}
	for _, s := range p.Sources {
		u, e := url.Parse(s)
		if e != nil || u.Scheme != "https" || u.Hostname() == "" || u.User != nil || u.RawQuery != "" {
			return bad
		}
	}
	repos := map[string]bool{}
	for _, c := range p.Components {
		key := strings.ToLower(c.Repo)
		if c.Path != "" && (!model.ActionRE.MatchString(c.Repo+"/"+c.Path+"@ref") || strings.Contains(c.Path, "..")) {
			return bad
		}
		if !model.ValidRepo(c.Repo) || repos[key] || p.Confidence == "verified" && len(c.SHAs) == 0 {
			return bad
		}
		repos[key] = true
		for _, sha := range c.SHAs {
			if !model.SHA.MatchString(sha) {
				return bad
			}
		}
		for _, ref := range c.Refs {
			if !model.ActionRE.MatchString(c.Repo + "@" + ref) {
				return bad
			}
		}
	}
	return nil
}
func List() []string {
	es, _ := packs.ReadDir(".")
	var ids []string
	for _, e := range es {
		ids = append(ids, strings.TrimSuffix(e.Name(), ".json"))
	}
	return ids
}
func Load(id string) (Pack, error) {
	var p Pack
	b, err := packs.ReadFile(id + ".json")
	if err != nil {
		b, err = model.Read(id, 1<<20)
		if err != nil {
			return p, errors.New("unknown incident ID or unreadable definition")
		}
	}
	if err = model.Decode(b, &p); err != nil {
		return p, err
	}
	return p, p.Validate()
}
func (p Pack) Lookup(action string) (Component, bool) {
	path, _, _ := strings.Cut(action, "@")
	parts := strings.Split(path, "/")
	if len(parts) >= 2 {
		for _, c := range p.Components {
			if strings.EqualFold(c.Repo, parts[0]+"/"+parts[1]) {
				return c, true
			}
		}
	}
	return Component{}, false
}
