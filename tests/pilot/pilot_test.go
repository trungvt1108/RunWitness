// Package pilot is a pre-implementation counterexample study, independent of the CLI.
package pilot

import (
	"crypto/sha256"
	"testing"
)

func TestCounterexamples(t *testing.T) {
	type job struct{ resolved, ran, log bool }
	cases := [][]job{{{true, true, true}, {false, false, true}}, {{true, false, true}}, {{true, true, false}}}
	for i, history := range cases {
		var latest, anyLog, observed, missing bool
		for _, j := range history {
			latest = j.resolved && j.log
			anyLog = anyLog || latest
			observed = observed || j.ran
			missing = missing || !j.log
		}
		t.Logf("H%d latest=%t all=%t latent=%t missing=%t", i+1, latest, anyLog, observed, missing)
		if (i != 0 || latest || !anyLog || !observed) && (i != 1 || !anyLog || observed) && (i != 2 || anyLog || !observed || !missing) {
			t.Fatal("counterexample absent")
		}
	}
	original := []byte("1,setup,download\n2,step,skipped\n")
	ref := sha256.Sum256(original)
	altered := append([]byte(nil), original...)
	altered[0] = '3'
	if ref == sha256.Sum256(altered) {
		t.Fatal("edit undetected")
	}
	t.Log("H4 trusted digest rejected changed source")
}
