package bundle

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"sync"
	"sync/atomic"
	"testing"

	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"github.com/trungvt1108/RunWitness/internal/reporting"
)

func fixture(t *testing.T) (model.Source, incidents.Pack) {
	t.Helper()
	data, e := os.ReadFile("../../benchmarks/samples/data.json")
	if e != nil {
		t.Fatal(e)
	}
	s, e := parser.Import(data)
	if e != nil {
		t.Fatal(e)
	}
	p, e := incidents.Load("../../benchmarks/samples/incident.json")
	if e != nil {
		t.Fatal(e)
	}
	return s, p
}
func saveCase(t *testing.T) (string, Case) {
	t.Helper()
	s, p := fixture(t)
	dir := filepath.Join(t.TempDir(), "bundle")
	c, e := Save(dir, s, p)
	if e != nil {
		t.Fatal(e)
	}
	if len(c.Report.Findings) == 0 || !c.Report.Alert || c.Report.Affected {
		t.Fatal("expected a reported exposure control without authenticated entry")
	}
	return dir, c
}
func replace(t *testing.T, path string, b []byte) {
	t.Helper()
	if e := os.WriteFile(path, b, 0600); e != nil {
		t.Fatal(e)
	}
}
func read(t *testing.T, path string) []byte {
	t.Helper()
	b, e := os.ReadFile(path)
	if e != nil {
		t.Fatal(e)
	}
	return b
}
func rehash(t *testing.T, dir, name string, data []byte) {
	t.Helper()
	path := filepath.Join(dir, "manifest.json")
	var m Manifest
	if e := json.Unmarshal(read(t, path), &m); e != nil {
		t.Fatal(e)
	}
	replace(t, filepath.Join(dir, name), data)
	m.Files[name] = model.Digest(data)
	replace(t, path, reporting.JSON(m))
}
func TestOfflineRoundTripAndExternalAnchor(t *testing.T) {
	dir, c := saveCase(t)
	replay, e := Verify(dir, c.Digest, true)
	if e != nil || !reflect.DeepEqual(c, replay) {
		t.Fatalf("replay mismatch %v", e)
	}
	other := filepath.Join(t.TempDir(), "same")
	same, e := Save(other, c.Source, c.Pack)
	if e != nil || same.Digest != c.Digest {
		t.Fatal("reproduction failed", e)
	}
	if _, e = Save(other, c.Source, c.Pack); e == nil {
		t.Fatal("overwrote existing bundle")
	}
	c.Source.Repo = "test/different"
	other = filepath.Join(t.TempDir(), "replaced")
	if _, e = Save(other, c.Source, c.Pack); e != nil {
		t.Fatal(e)
	}
	if _, e = Verify(other, "", true); e != nil {
		t.Fatal("replacement expected to be self-consistent", e)
	}
	if _, e = Verify(other, c.Digest, true); e == nil {
		t.Fatal("trusted anchor ignored")
	}
	extra := filepath.Join(dir, "notes")
	if e = Exclusive(extra, []byte("extra")); e != nil {
		t.Fatal(e)
	}
	if e = Exclusive(extra, nil); e == nil {
		t.Fatal("file overwrite")
	}
	if _, e = Verify(dir, c.Digest, true); e == nil {
		t.Fatal("unknown entry accepted")
	}
	if _, e = Verify(dir, c.Digest, false); e != nil {
		t.Fatal(e)
	}
}
func TestRejectTamperingEvenWithRecalculatedDigests(t *testing.T) {
	for _, tc := range []struct {
		name, file string
		mutate     func(Case) []byte
	}{
		{"duplicate evidence", "report.json", func(c Case) []byte {
			r := c.Report
			r.Evidence = append(r.Evidence, r.Evidence[0])
			return reporting.JSON(r)
		}},
		{"duplicate finding", "report.json", func(c Case) []byte {
			r := c.Report
			r.Findings = append(r.Findings, r.Findings[0])
			return reporting.JSON(r)
		}},
		{"dangling link", "report.json", func(c Case) []byte { r := c.Report; r.Findings[0].Evidence[0] = "missing"; return reporting.JSON(r) }},
		{"unsupported positive", "report.json", func(c Case) []byte {
			r := c.Report
			r.Findings[0].SHA = strings.Repeat("1", 40)
			return reporting.JSON(r)
		}},
		{"coverage", "report.json", func(c Case) []byte { r := c.Report; delete(r.Coverage, "logs"); return reporting.JSON(r) }},
		{"summary", "report.json", func(c Case) []byte { r := c.Report; r.Affected = !r.Affected; return reporting.JSON(r) }},
		{"bad incident", "incident.json", func(c Case) []byte { c.Pack.Components = nil; return reporting.JSON(c.Pack) }},
		{"wrong hierarchy", "source.json", func(c Case) []byte { c.Source.Runs[0].History[0].Number = 99; return reporting.JSON(c.Source) }},
		{"different observation", "source.json", func(c Case) []byte {
			c.Source.Runs[0].History[0].Jobs[0].Name = "replaced"
			return reporting.JSON(c.Source)
		}},
		{"markup", "report.html", func(Case) []byte { return []byte("edited") }},
		{"markdown", "report.md", func(Case) []byte { return []byte("edited") }},
	} {
		t.Run(tc.name, func(t *testing.T) {
			dir, c := saveCase(t)
			rehash(t, dir, tc.file, tc.mutate(c))
			if _, e := Verify(dir, "", true); e == nil {
				t.Fatal("rehash accepted")
			}
			if _, e := Verify(dir, c.Digest, true); e == nil {
				t.Fatal("anchor ignored")
			}
		})
	}
}
func TestBundleFilePolicy(t *testing.T) {
	dir, c := saveCase(t)
	path := filepath.Join(dir, "report.md")
	replace(t, path, []byte("changed"))
	if _, e := Verify(dir, "", false); e == nil {
		t.Fatal("missing digest check")
	}
	if e := os.Remove(path); e != nil {
		t.Fatal(e)
	}
	if _, e := Verify(dir, "", false); e == nil {
		t.Fatal("missing file")
	}
	replace(t, filepath.Join(dir, "unlisted"), nil)
	if _, e := Verify(dir, "", true); e == nil {
		t.Fatal("unexpected file")
	}
	replace(t, filepath.Join(dir, "manifest.json"), []byte("{}"))
	if _, e := Verify(dir, "", false); e == nil {
		t.Fatal("invalid manifest")
	}
	if _, e := Verify(path, "", true); e == nil {
		t.Fatal("bad directory")
	}
	if _, e := Verify(t.TempDir(), "", true); e == nil {
		t.Fatal("missing manifest")
	}
	invalid := filepath.Join(t.TempDir(), "invalid")
	if _, e := Save(invalid, model.Source{}, c.Pack); e == nil {
		t.Fatal("bad source")
	}
	if _, e := Save(invalid, c.Source, incidents.Pack{}); e == nil {
		t.Fatal("bad incident")
	}
}
func TestExclusivePublish(t *testing.T) {
	s, p := fixture(t)
	output := filepath.Join(t.TempDir(), "same")
	var wg sync.WaitGroup
	var count atomic.Int32
	for range 4 {
		wg.Go(func() {
			if _, e := Save(output, s, p); e == nil {
				count.Add(1)
			}
		})
	}
	wg.Wait()
	if count.Load() != 1 {
		t.Fatal("expected exactly one publisher")
	}
	if _, e := Verify(output, "", true); e != nil {
		t.Fatal(e)
	}
}
func TestReportEscaping(t *testing.T) {
	s, p := fixture(t)
	const dangerous = "<script>alert(1)</script>"
	p.Limitations = dangerous
	s.Runs[0].Workflow = dangerous
	dir := filepath.Join(t.TempDir(), "escaped")
	c, e := Save(dir, s, p)
	if e != nil {
		t.Fatal(e)
	}
	for _, name := range []string{"report.html", "report.md"} {
		if b := read(t, filepath.Join(dir, name)); bytes.Contains(b, []byte(dangerous)) {
			t.Fatal("active markup in", name)
		}
	}
	if _, e = Verify(dir, c.Digest, true); e != nil {
		t.Fatal(e)
	}
}
