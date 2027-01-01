package integration

import (
	"encoding/json"
	"github.com/trungvt1108/RunWitness/internal/model"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
)

func TestStandalone(t *testing.T) {
	root := t.TempDir()
	exe := filepath.Join(root, "rw")
	if runtime.GOOS == "windows" {
		exe += ".exe"
	}
	if out, e := exec.Command("go", "build", "-o", exe, "../../cmd/runwitness").CombinedOutput(); e != nil {
		t.Fatalf("%s %v", out, e)
	}
	run := func(want int, args ...string) []byte {
		cmd := exec.Command(exe, args...)
		cmd.Dir = root
		cmd.Env = []string{"SystemRoot=" + os.Getenv("SystemRoot"), "TEMP=" + root, "TMP=" + root, "NO_COLOR=1", "HTTPS_PROXY=http://127.0.0.1:1"}
		out, e := cmd.Output()
		if cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != want {
			t.Fatalf("%s exit want %d got %v", args[0], want, e)
		}
		return out
	}
	data := run(0, "demo", "--output", "case", "--json", "--offline")
	var r struct {
		Findings []struct{ ID, Verdict string }
	}
	if json.Unmarshal(data, &r) != nil || len(r.Findings) != 4 {
		t.Fatal("demo JSON")
	}
	var labels []string
	for _, f := range r.Findings {
		labels = append(labels, f.Verdict)
	}
	golden, e := os.ReadFile("demo.golden")
	if e != nil || strings.TrimSpace(strings.ReplaceAll(string(golden), "\r", "")) != strings.Join(labels, "\n") {
		t.Fatalf("golden mismatch %v", labels)
	}
	m, e := os.ReadFile(filepath.Join(root, "case", "manifest.json"))
	if e != nil {
		t.Fatal(e)
	}
	run(0, "verify", "case", "--strict", "--digest", model.Digest(m))
	run(4, "verify", "case", "--digest", strings.Repeat("0", 64))
	run(3, "analyze", "case")
	run(0, "explain", r.Findings[0].ID, "--bundle", "case")
	run(0, "export", "case", "--format", "html", "--output", "report.html")
	run(7, "export", "case", "--format", "html", "--output", "report.html")
	run(5, "collect", "--repo", "example/repo", "--offline")
	run(0, "compare", "case", "case")
}
