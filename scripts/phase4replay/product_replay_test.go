package main

import (
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
	"os"
	"path/filepath"
	"testing"
)

func TestPinnedHostedSourceRemainsReplayable(t *testing.T) {
	root, err := filepath.Abs("../..")
	if err != nil {
		t.Fatal(err)
	}
	t.Chdir(root)
	source := "benchmarks/phase4/live/case"
	data, err := os.ReadFile(filepath.Join(source, "manifest.json"))
	if err != nil {
		t.Fatal(err)
	}
	originalArgs := os.Args
	t.Cleanup(func() { os.Args = originalArgs })
	output := filepath.Join(t.TempDir(), "derived")
	os.Args = []string{"phase4replay", source, output, model.Digest(data)}
	main()
	c, err := bundle.Verify(output, "", true)
	if err != nil {
		t.Fatal(err)
	}
	if len(c.Source.Runs) != 48 || len(c.Report.Jobs) != 240 || c.Report.Affected {
		t.Fatal("projection scope changed")
	}
	if c.Source.Requests != 426 {
		t.Fatal("source collection receipts changed")
	}
}
