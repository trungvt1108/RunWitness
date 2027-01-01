package main

import (
	"crypto/sha256"
	"debug/buildinfo"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/internal/model"
)

func TestBuildReleaseOutputsAndIntegrity(t *testing.T) {
	if testing.Short() {
		t.Skip("five target release integration")
	}
	t.Chdir(filepath.Join("..", ".."))
	dir := filepath.Join(t.TempDir(), "release")
	if e := buildRelease(dir); e != nil {
		t.Fatal(e)
	}
	data, e := os.ReadFile(filepath.Join(dir, "SHA256SUMS"))
	if e != nil {
		t.Fatal(e)
	}
	lines := strings.Split(strings.TrimSpace(string(data)), "\n")
	if len(lines) != 6 {
		t.Fatalf("expected 5 targets and SBOM, got %d", len(lines))
	}
	seen := map[string]bool{}
	for _, line := range lines {
		digest, name, ok := strings.Cut(line, "  ")
		if !ok || !filepath.IsLocal(name) || seen[name] {
			t.Fatalf("invalid checksum entry %q", line)
		}
		seen[name] = true
		b, e := os.ReadFile(filepath.Join(dir, name))
		if e != nil {
			t.Fatal(e)
		}
		if digest != fmt.Sprintf("%x", sha256.Sum256(b)) {
			t.Fatalf("digest mismatch for %s", name)
		}
		if name != "sbom.cdx.json" {
			info, e := buildinfo.ReadFile(filepath.Join(dir, name))
			if e != nil {
				t.Fatal(e)
			}
			settings := map[string]string{}
			for _, s := range info.Settings {
				settings[s.Key] = s.Value
			}
			if settings["CGO_ENABLED"] != "0" || !strings.Contains(name, settings["GOOS"]+"-"+settings["GOARCH"]) {
				t.Fatal(name, settings)
			}
		}
	}
	for _, name := range []string{"windows-amd64.exe", "linux-amd64", "linux-arm64", "darwin-amd64", "darwin-arm64"} {
		if !seen["runwitness-"+name] {
			t.Fatal("missing target", name)
		}
	}
	b, e := os.ReadFile(filepath.Join(dir, "sbom.cdx.json"))
	if e != nil {
		t.Fatal(e)
	}
	var bom struct {
		Format     string              `json:"bomFormat"`
		Components []map[string]string `json:"components"`
		Metadata   struct {
			Component map[string]string `json:"component"`
		} `json:"metadata"`
	}
	if e := json.Unmarshal(b, &bom); e != nil {
		t.Fatal(e)
	}
	if bom.Format != "CycloneDX" || len(bom.Components) < 2 || bom.Metadata.Component["version"] != model.Version {
		t.Fatal(bom)
	}
	if e := buildRelease(dir); e == nil {
		t.Fatal("existing release overwritten")
	}
}

func TestBuildReleaseRejectsBlockedParentAndBuildFailure(t *testing.T) {
	root := t.TempDir()
	block := filepath.Join(root, "file")
	if e := os.WriteFile(block, []byte("keep"), 0600); e != nil {
		t.Fatal(e)
	}
	if e := buildRelease(filepath.Join(block, "release")); e == nil {
		t.Fatal("file accepted as parent")
	}
	t.Chdir(root)
	if e := buildRelease(filepath.Join(root, "no-module")); e == nil {
		t.Fatal("missing module accepted")
	}
}
