package model

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestStrictJSON(t *testing.T) {
	for _, raw := range []string{"", "\xff", "{", `{"repo":"x","REPO":"y"}`, `{"runs":[{"id":1,"id":1}]}`, `{"unknown":null}`, `{"repo":0}`, `{}{}`, strings.Repeat("[", 35) + strings.Repeat("]", 35)} {
		if Decode([]byte(raw), new(Source)) == nil {
			t.Errorf("accepted invalid input %q", raw)
		}
	}
	var v Source
	if err := Decode([]byte(`{"repo":"a/b","runs":[{"id":1}]}`), &v); err != nil || v.Repo != "a/b" {
		t.Fatal(err)
	}
	for _, s := range []string{"a/b?sig", "a/.", "a/..", ".a/dir", "aa/dir/file", "a//b"} {
		if ValidRepo(s) {
			t.Error(s)
		}
	}
}
func TestBoundedFile(t *testing.T) {
	d := t.TempDir()
	f := filepath.Join(d, "file")
	if _, err := Read(f, 1); err == nil {
		t.Fatal("missing file")
	}
	if err := os.WriteFile(f, []byte("ab"), 0600); err != nil {
		t.Fatal(err)
	}
	if _, err := Read(f, 1); err == nil {
		t.Fatal("size")
	}
	if _, err := Read(d, 10); err == nil {
		t.Fatal("directory")
	}
	if data, err := Read(f, 2); err != nil || string(data) != "ab" {
		t.Fatal(err)
	}
	link := filepath.Join(d, "link")
	if os.Symlink(f, link) == nil {
		if _, err := Read(link, 2); err == nil {
			t.Fatal("link followed")
		}
	}
}
func TestValidateProjection(t *testing.T) {
	const stamp = "2025-01-01T00:00:00Z"
	makeSource := func() Source {
		j := Job{ID: 123, Status: "ok", Digest: Digest([]byte("y")), Steps: []Step{{Number: 1}}, Events: []Event{{Line: 1, Time: stamp, Action: "demo/a@v1", Kind: "group"}}}
		a := Attempt{Number: 1, Expected: 1, Jobs: []Job{j}}
		r := Run{ID: 13, Attempts: 1, Created: stamp, History: []Attempt{a}, Config: Config{Digest: Digest([]byte("x")), Status: "ok", Jobs: []Definition{{Key: "test", Uses: []Use{{Action: "demo/a@v1"}}}}}}
		return Source{Version: "1", Repo: "acme/repo", Collected: stamp, Origin: "synthetic", Expected: 1, Runs: []Run{r}}
	}
	for i := 0; i < 17; i++ {
		s := makeSource()
		if err := s.Validate(); err != nil {
			t.Fatal(err)
		}
		r := &s.Runs[0]
		a := &r.History[0]
		j := &a.Jobs[0]
		switch i {
		case 0:
			s.Version = ""
		case 1:
			s.Runs = append(s.Runs, *r)
		case 2:
			r.YAML = "raw"
		case 3:
			r.Config.Jobs[0].Uses[0].Action = "invalid"
		case 4:
			r.Config.Jobs = nil
		case 5:
			a.Number = 2
		case 6:
			a.Jobs = append(a.Jobs, *j)
		case 7:
			j.Name = strings.Repeat("x", 257)
		case 8:
			j.Steps = append(j.Steps, j.Steps[0])
		case 9:
			j.Events = append(j.Events, j.Events[0])
		case 10:
			j.Log = "raw"
		case 11:
			j.Events[0].Kind = "unsupported"
		case 12:
			j.Events[0].SHA = "illegal"
		case 13:
			j.Events[0].Time = "yesterday"
		case 14:
			j.Status = ""
		case 16:
			j.Status = "denied"
		case 15:
			s.Runs = nil
			for n := 1; n <= 101; n++ {
				item := *r
				item.ID = int64(n)
				item.Attempts = 1000
				s.Runs = append(s.Runs, item)
			}
		}
		if s.Validate() == nil {
			t.Errorf("invalid projection accepted in case %d", i)
		}
	}
}
func FuzzDecode(f *testing.F) {
	f.Add([]byte(`{"repo":"a/b"}`))
	f.Add([]byte(`{"a":1,"A":2}`))
	f.Add([]byte(`[[[`))
	f.Fuzz(func(t *testing.T, b []byte) {
		var s Source
		if Decode(b, &s) == nil {
			_ = s.Validate()
		}
	})
}
