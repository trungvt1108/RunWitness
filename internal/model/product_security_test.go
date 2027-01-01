package model

import (
	"strings"
	"testing"
)

func productSource() Source {
	stamp := "2025-01-01T00:00:00Z"
	return Source{Version: "1", Repo: "lab/evidence", Origin: "import", Collected: stamp, Expected: 1,
		Runs: []Run{{ID: 1, Attempts: 1, Created: stamp, Head: strings.Repeat("a", 40),
			Config:  Config{Status: "ok", Digest: Digest([]byte("workflow")), Jobs: []Definition{{Key: "build", Uses: []Use{{Action: "lab/action@v1"}}}}},
			History: []Attempt{{Number: 1, Expected: 1, Jobs: []Job{{ID: 2, Status: "missing", Steps: []Step{{Number: 1, Name: "Set up job"}}}}}}}}}
}

func TestProjectionBoundsAndHistoricalIdentity(t *testing.T) {
	cases := []struct {
		name   string
		change func(*Source)
	}{
		{"bad origin", func(s *Source) { s.Origin = "remote-unchecked" }},
		{"unknown inventory below sentinel", func(s *Source) { s.Expected = -2 }},
		{"oversized declared inventory", func(s *Source) { s.Expected = 100000001 }},
		{"bad collection clock", func(s *Source) { s.Collected = "tomorrow" }},
		{"run population limit", func(s *Source) { s.Runs = make([]Run, 10001) }},
		{"run identity", func(s *Source) { s.Runs[0].ID = 0 }},
		{"attempt count", func(s *Source) { s.Runs[0].Attempts = 1001 }},
		{"malformed workflow digest", func(s *Source) { s.Runs[0].Config.Digest = "x" }},
		{"unbounded definition inventory", func(s *Source) { s.Runs[0].Config.Jobs = make([]Definition, 513) }},
		{"declaration bound", func(s *Source) {
			s.Runs[0].Config.Jobs[0].Uses = make([]Use, 4097)
			for i := range s.Runs[0].Config.Jobs[0].Uses {
				s.Runs[0].Config.Jobs[0].Uses[i].Action = "lab/action@v1"
			}
		}},
		{"action length", func(s *Source) { s.Runs[0].Config.Jobs[0].Uses[0].Action = "lab/action@" + strings.Repeat("a", 257) }},
		{"attempt inventory", func(s *Source) { s.Runs[0].History[0].Expected = -2 }},
		{"attempt upper inventory", func(s *Source) { s.Runs[0].History[0].Expected = 1000001 }},
		{"duplicate history", func(s *Source) { s.Runs[0].History = append(s.Runs[0].History, s.Runs[0].History[0]) }},
		{"wrong historical head", func(s *Source) { s.Runs[0].History[0].Revision = strings.Repeat("b", 40) }},
		{"unproven child revision", func(s *Source) { s.Runs[0].History[0].Workflow = &Config{Status: "ok", Digest: Digest(nil)} }},
		{"unproven call lineage", func(s *Source) {
			a := &s.Runs[0].History[0]
			a.Revision = s.Runs[0].Head
			a.Workflow = &Config{Status: "ok", Digest: Digest(nil), Jobs: []Definition{{Parent: "caller / ", ChildDigest: "bad"}}}
		}},
		{"child action", func(s *Source) {
			a := &s.Runs[0].History[0]
			a.Revision = s.Runs[0].Head
			a.Workflow = &Config{Status: "ok", Digest: Digest(nil), Jobs: []Definition{{Uses: []Use{{Action: "local/script"}}}}}
		}},
		{"negative group counter", func(s *Source) { s.Runs[0].History[0].Jobs[0].Groups = -1 }},
		{"overflow group counter", func(s *Source) { s.Runs[0].History[0].Jobs[0].Groups = 16000001 }},
		{"too many service rows", func(s *Source) { s.Runs[0].History[0].Jobs[0].Steps = make([]Step, 1001) }},
		{"too many events", func(s *Source) { s.Runs[0].History[0].Jobs[0].Events = make([]Event, 10001) }},
		{"step zero", func(s *Source) { s.Runs[0].History[0].Jobs[0].Steps[0].Number = 0 }},
		{"event without log", func(s *Source) { s.Runs[0].History[0].Jobs[0].Events = []Event{{}} }},
		{"ordinal outside retained ledger", func(s *Source) {
			j := &s.Runs[0].History[0].Jobs[0]
			j.Status = "ok"
			j.Digest = Digest(nil)
			j.Events = []Event{{Line: 1, Ordinal: 1, Time: s.Collected, Kind: "group", Action: "lab/action@v1"}}
		}},
		{"unexpected attempt filter", func(s *Source) { s.Runs[0].History[0].InWindow = "IN_SCOPE" }},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			s := productSource()
			if e := s.Validate(); e != nil {
				t.Fatal(e)
			}
			tc.change(&s)
			if s.Validate() == nil {
				t.Fatal("unsafe projection accepted")
			}
		})
	}
}

func TestCollectionScopeCannotInventWindowOrBudget(t *testing.T) {
	cases := []struct {
		name   string
		change func(*Source)
	}{
		{"invalid filter", func(s *Source) { s.Scope.Filter = "other" }},
		{"negative budget", func(s *Source) { s.Scope.Budget = -1 }},
		{"excess budget", func(s *Source) { s.Scope.Budget = 100001 }},
		{"request over budget", func(s *Source) { s.Requests = 3 }},
		{"invalid limit", func(s *Source) { s.Scope.Limit = 0 }},
		{"population over limit", func(s *Source) { s.Scope.Limit = 0 }},
		{"resume below zero", func(s *Source) { s.Scope.ResumeHits = -1 }},
		{"resume over inventory", func(s *Source) { s.Scope.ResumeHits = 2 }},
		{"attempt window mismatch", func(s *Source) {
			s.Scope.Filter = "attempt_started"
			s.Since = s.Collected
			s.Runs[0].History[0].Started = s.Collected
			s.Runs[0].History[0].InWindow = "BEFORE"
		}},
		{"excluded window retains jobs", func(s *Source) {
			s.Scope.Filter = "attempt_started"
			s.Since = "2025-01-02T00:00:00Z"
			a := &s.Runs[0].History[0]
			a.Started = s.Collected
			a.InWindow = "BEFORE"
		}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			s := productSource()
			s.Scope = &InventoryScope{Filter: "created", Limit: 1, Budget: 2}
			if e := s.Validate(); e != nil {
				t.Fatal(e)
			}
			tc.change(&s)
			if s.Validate() == nil {
				t.Fatal("scope assertion accepted")
			}
		})
	}
	// A genuinely excluded attempt retains its receipt while containing no jobs.
	s := productSource()
	s.Scope = &InventoryScope{Filter: "attempt_started", Limit: 1}
	s.Since = "2025-01-02T00:00:00Z"
	a := &s.Runs[0].History[0]
	a.Started = s.Collected
	a.InWindow = "BEFORE"
	a.Jobs = nil
	if e := s.Validate(); e != nil {
		t.Fatal("excluded attempt receipt rejected", e)
	}
	s.Since = ""
	s.Until = "2024-12-31T00:00:00Z"
	a.InWindow = "AFTER"
	if e := s.Validate(); e != nil {
		t.Fatal(e)
	}
	a.Started = ""
	a.InWindow = "UNKNOWN"
	if e := s.Validate(); e != nil {
		t.Fatal(e)
	}
}
