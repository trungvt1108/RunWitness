package incidents

import (
	"strings"
	"testing"
)

func TestEmbedded(t *testing.T) {
	for _, id := range List() {
		p, e := Load(id)
		if e != nil || p.ID != id {
			t.Fatal(id, e)
		}
		for _, c := range p.Components {
			if _, ok := p.Lookup(strings.ToUpper(c.Repo) + "@v1"); !ok {
				t.Fatal("case")
			}
			if _, ok := p.Lookup(c.Repo + "-other@v1"); ok {
				t.Fatal("prefix collision")
			}
		}
	}
}
func TestInvalid(t *testing.T) {
	for _, mutate := range []func(*Pack){
		func(p *Pack) { p.Sources = []string{"https://example.org/?signature=hidden"} },
		func(p *Pack) { p.Version = "2" }, func(p *Pack) { p.End = "2024-01-01T00:00:00Z" },
		func(p *Pack) { p.Start = "yesterday" }, func(p *Pack) { p.Components[0].SHAs = []string{"short"} },
		func(p *Pack) { p.Components[0].Refs = []string{"invalid ref"} },
		func(p *Pack) { p.Components[0].Path = "../other" }, func(p *Pack) { p.Components = nil },
		func(p *Pack) { p.Components = append(p.Components, p.Components[0]) },
	} {
		p, e := Load("synthetic")
		if e != nil {
			t.Fatal(e)
		}
		mutate(&p)
		if p.Validate() == nil {
			t.Fatal("invalid pack accepted")
		}
	}
}
