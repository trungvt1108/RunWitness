package collector

import (
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"strings"
	"testing"
)

func TestReferenceProof(t *testing.T) {
	const repo = "fiction/demo"
	rev := strings.Repeat("b", 40)
	base := ".github/workflows/"
	origin := model.Run{Head: rev, Event: "push", Config: parser.Workflow("jobs:\n  start:\n    uses: ./" + base + "leaf.yml\n")}
	callee := parser.Workflow("jobs:\n  build:\n    steps:\n      - uses: fiction/examples/ci@v3\n")
	if callee.Status != "ok" {
		t.Fatal(callee.Status)
	}
	for _, tc := range []struct {
		file, ref string
		valid     bool
	}{{base + "leaf.yml", rev, true}, {base + "leaf.yml", "main", false}, {base + "leaf.yml", strings.Repeat("1", 40), false}, {base + "different.yml", rev, false}, {"../other.yml", rev, false}} {
		cfg, err := LocalChild(origin, repo, tc.file, tc.ref, callee)
		if (err == nil) != tc.valid {
			t.Fatal("unexpected revision verdict", tc)
		}
		if err == nil && (len(cfg.Jobs) != 1 || cfg.Jobs[0].ChildDigest != callee.Digest || cfg.Jobs[0].Name != "start / build") {
			t.Fatal("lineage lost")
		}
	}
	loader := func(run model.Run) model.Config {
		if run.Workflow == base+"leaf.yml" {
			return parser.Workflow("jobs:\n  next:\n    uses: ./" + base + "end.yml\n")
		}
		return callee
	}
	link := childRef{Path: repo + "/" + base + "leaf.yml@" + rev, SHA: rev}
	leaf := childRef{Path: repo + "/" + base + "end.yml@" + rev, SHA: rev}
	cfg, err := expand(origin, repo, []childRef{link, leaf}, loader)
	if err != nil || len(cfg.Jobs) != 1 || cfg.Jobs[0].Name != "start / next / build" || cfg.Jobs[0].ChildDigest != callee.Digest {
		t.Fatal("historical nested edge not bound", err)
	}
	for _, refs := range [][]childRef{nil, {link}, {leaf}, {{Path: "peer/repo/" + base + "leaf.yml@main", SHA: rev}}, {link, {Path: leaf.Path, SHA: strings.Repeat("0", 40)}}} {
		if _, err := expand(origin, repo, refs, loader); err == nil {
			t.Fatal("unbound edge accepted")
		}
	}
	if _, err := expand(origin, repo, []childRef{link}, func(model.Run) model.Config { return origin.Config }); err == nil {
		t.Fatal("cycle accepted")
	}
}

func TestReceiptBoundToAttempt(t *testing.T) {
	a := model.Attempt{Number: 2, Expected: 3, Jobs: []model.Job{{ID: 13, Status: "ok", Digest: model.Digest([]byte(testLog))}, {ID: 16, Status: "missing"}, {ID: 17, Conclusion: "skipped"}}}
	z := zipData(t, "retry.txt")
	report := InspectArchive(11, a, z)
	if report.Native != "PARTIAL" || report.Census != "PARTIAL" || len(report.Receipts) != 2 || report.Receipts[0].Attempt != 2 || report.Receipts[0].Job != 13 || report.Expected != 2 || report.Observed != 1 {
		t.Fatalf("lost inventory %+v", report)
	}
	a.Jobs[1].Digest = a.Jobs[0].Digest
	a.Jobs[1].Status = "ok"
	report = InspectArchive(11, a, zipData(t, "a.txt", "b.txt"))
	if report.Native != "COUNT_ONLY" {
		t.Fatal("duplicate body treated as identity")
	}
	a.Expected = -1
	if InspectArchive(11, a, z).Census != "UNKNOWN_INVENTORY" {
		t.Fatal("false closure")
	}
	a.Expected = 1
	a.Jobs = a.Jobs[:1]
	if InspectArchive(11, a, z).Native != "CORRELATED" {
		t.Fatal("unique digest not recovered")
	}
	if InspectArchive(11, a, nil).Native != "UNREADABLE" {
		t.Fatal("invalid ZIP")
	}
}
