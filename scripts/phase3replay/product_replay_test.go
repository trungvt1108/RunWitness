package main

import (
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"os"
	"path/filepath"
	"testing"
)

func TestHistoricalReplayProducesVerifiableDerivedBundles(t *testing.T) {
	root, err := filepath.Abs("../..")
	if err != nil {
		t.Fatal(err)
	}
	t.Chdir(root)
	originalArgs := os.Args
	t.Cleanup(func() { os.Args = originalArgs })
	output := filepath.Join(t.TempDir(), "replay")
	os.Args = []string{"phase3replay", output}
	main()
	for _, name := range []string{"literal", "enriched"} {
		c, err := bundle.Verify(filepath.Join(output, name), "", true)
		if err != nil {
			t.Fatal(name, err)
		}
		if len(c.Report.Jobs) != 320 || len(c.Source.Runs) != 48 {
			t.Fatal("historical population changed")
		}
		if c.Report.Affected {
			t.Fatal("plaintext promoted to authenticated entry")
		}
	}
}
