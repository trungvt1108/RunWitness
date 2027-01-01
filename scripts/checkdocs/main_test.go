package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func writeDoc(t *testing.T, root, path, body string) {
	t.Helper()
	p := filepath.Join(root, path)
	if e := os.MkdirAll(filepath.Dir(p), 0700); e != nil {
		t.Fatal(e)
	}
	if e := os.WriteFile(p, []byte(body), 0600); e != nil {
		t.Fatal(e)
	}
}
func TestCheckLinksFollowsRepositoryScope(t *testing.T) {
	root := t.TempDir()
	writeDoc(t, root, "README.md", "[local](docs/note.md) [remote](https://example.org) [anchor](#a)")
	writeDoc(t, root, "docs/note.md", "[back](../README.md)")
	writeDoc(t, root, "notes.txt", "[missing](gone.md)")
	for _, folder := range []string{".git", "dist", ".tools", "evidence", "cache.checkpoint"} {
		writeDoc(t, root, folder+"/untrusted.md", "[outside](../../missing.md)")
	}
	count, e := checkLinks(root)
	if e != nil || count != 2 {
		t.Fatal(count, e)
	}
}
func TestCheckLinksRejectsBrokenAndEscapingReferences(t *testing.T) {
	for _, tc := range []struct{ name, body, want string }{
		{"missing", "[missing](absent.md)", "missing"},
		{"outside", "[escape](../outside.md)", "outside repository"},
		{"bad URL", "[malformed](%zz)", "invalid URL escape"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			root := t.TempDir()
			writeDoc(t, root, "README.md", tc.body)
			if _, e := checkLinks(root); e == nil || !strings.Contains(e.Error(), tc.want) {
				t.Fatal(e)
			}
		})
	}
	if _, e := checkLinks(filepath.Join(t.TempDir(), "missing-root")); e == nil {
		t.Fatal("missing root accepted")
	}
}
func TestCheckLinksDoesNotWalkSymlinkDirectories(t *testing.T) {
	root := t.TempDir()
	outside := t.TempDir()
	writeDoc(t, outside, "hostile.md", "[outside](../../other.md)")
	if e := os.Symlink(outside, filepath.Join(root, "linked")); e != nil {
		t.Skip(e)
	}
	if count, e := checkLinks(root); e != nil || count != 0 {
		t.Fatal(count, e)
	}
}
