// Command release builds unsigned local binaries. It has no publishing capability.
package main

import (
	"crypto/sha256"
	"debug/buildinfo"
	"encoding/json"
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/model"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

func main() {
	if len(os.Args) != 2 {
		log.Fatal("usage: go run ./scripts/release NEW_DIRECTORY")
	}
	if err := buildRelease(os.Args[1]); err != nil {
		log.Fatal(err)
	}
}

func buildRelease(dir string) error {
	if err := os.MkdirAll(filepath.Dir(dir), 0755); err != nil {
		return err
	}
	if err := os.Mkdir(dir, 0755); err != nil {
		return fmt.Errorf("choose a new output directory: %w", err)
	}
	var sums strings.Builder
	record := func(name string) error {
		b, e := os.ReadFile(filepath.Join(dir, name))
		if e != nil {
			return e
		}
		fmt.Fprintf(&sums, "%x  %s\n", sha256.Sum256(b), name)
		return nil
	}
	for i, target := range []string{"windows-amd64", "linux-amd64", "linux-arm64", "darwin-amd64", "darwin-arm64"} {
		osname, arch, _ := strings.Cut(target, "-")
		name := "runwitness-" + target
		if osname == "windows" {
			name += ".exe"
		}
		path := filepath.Join(dir, name)
		cmd := exec.Command("go", "build", "-mod=readonly", "-buildvcs=false", "-trimpath", "-o", path, "./cmd/runwitness")
		cmd.Env = append(os.Environ(), "GOOS="+osname, "GOARCH="+arch, "CGO_ENABLED=0")
		cmd.Stderr = os.Stderr
		if e := cmd.Run(); e != nil {
			return e
		}
		info, e := buildinfo.ReadFile(path)
		if e != nil {
			return e
		}
		fmt.Println(name, info.GoVersion)
		if i == 0 {
			modules := []map[string]string{{"type": "library", "name": "Go standard library", "version": info.GoVersion}}
			for _, d := range info.Deps {
				modules = append(modules, map[string]string{"type": "library", "name": d.Path, "version": d.Version})
			}
			bom := map[string]any{"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1, "metadata": map[string]any{"component": map[string]string{"type": "application", "name": "RunWitness", "version": model.Version}}, "components": modules}
			b, e := json.MarshalIndent(bom, "", "  ")
			if e != nil {
				return e
			}
			if e = os.WriteFile(filepath.Join(dir, "sbom.cdx.json"), b, 0644); e != nil {
				return e
			}
			if e = record("sbom.cdx.json"); e != nil {
				return e
			}
		}
		if e = record(name); e != nil {
			return e
		}
	}
	return os.WriteFile(filepath.Join(dir, "SHA256SUMS"), []byte(sums.String()), 0644)
}
