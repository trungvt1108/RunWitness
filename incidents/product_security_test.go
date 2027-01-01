package incidents

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestCustomDefinitionStrictLoading(t *testing.T) {
	p, e := Load("synthetic")
	if e != nil {
		t.Fatal(e)
	}
	b, e := json.Marshal(p)
	if e != nil {
		t.Fatal(e)
	}
	path := filepath.Join(t.TempDir(), "custom.json")
	if e = os.WriteFile(path, b, 0600); e != nil {
		t.Fatal(e)
	}
	loaded, e := Load(path)
	if e != nil || loaded.ID != p.ID {
		t.Fatal(loaded, e)
	}
	for _, body := range []string{"{}", "{\"id\":\"synthetic\",\"id\":\"forged\"}", string(b) + " {}", strings.Repeat("x", (1<<20)+1)} {
		if e = os.WriteFile(path, []byte(body), 0600); e != nil {
			t.Fatal(e)
		}
		if _, e = Load(path); e == nil {
			t.Fatal("malformed, duplicate, trailing or oversized definition accepted")
		}
	}
	if _, e = Load(filepath.Join(t.TempDir(), "absent.json")); e == nil {
		t.Fatal("absent definition accepted")
	}
}
