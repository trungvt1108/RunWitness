package collector

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"io/fs"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/trungvt1108/RunWitness/internal/model"
)

func TestHistoricalChildContentUsesCorroboratedImmutableRevision(t *testing.T) {
	sha := strings.Repeat("a", 40)
	var paths []string
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		paths = append(paths, r.URL.Path)
		if r.URL.Query().Get("ref") != sha {
			t.Error("moving revision requested")
		}
		_ = json.NewEncoder(w).Encode(map[string]string{"encoding": "base64", "content": base64.StdEncoding.EncodeToString([]byte("on: workflow_call\njobs:\n  build:\n    steps:\n      - uses: lab/probe@v1\n"))})
	}))
	defer srv.Close()
	c := client{base: srv.URL, http: srv.Client()}
	r := model.Run{Head: sha, Event: "push", Config: model.Config{Status: "reusable_call", Digest: model.Digest([]byte("root")), Jobs: []model.Definition{{Key: "caller", Calls: "./.github/workflows/child.yml"}}}}
	refs := []childRef{{Path: "lab/repo/.github/workflows/child.yml@" + sha, SHA: sha}}
	cfg, e := c.resolveChildren(t.Context(), r, "lab/repo", refs, "run/1")
	if e != nil || cfg.Status != "ok" || len(cfg.Jobs) != 1 || cfg.Jobs[0].Parent != "caller / " || cfg.Jobs[0].ChildDigest == "" {
		t.Fatal(cfg, e)
	}
	if len(paths) != 1 || paths[0] != "/contents/.github/workflows/child.yml" {
		t.Fatal(paths)
	}
	refs[0].Path = "other/repo/.github/workflows/child.yml@" + sha
	if _, e = c.resolveChildren(t.Context(), r, "lab/repo", refs, "run/1"); e == nil || len(paths) != 1 {
		t.Fatal("cross-repository child fetched", e, paths)
	}
}

func TestArchiveRejectsSpecialFilesEmptyMembersAndExcessEntries(t *testing.T) {
	for _, mode := range []fs.FileMode{fs.ModeSymlink | 0777, fs.ModeNamedPipe | 0600, 0600} {
		var b bytes.Buffer
		z := zip.NewWriter(&b)
		h := &zip.FileHeader{Name: "job.txt", Method: zip.Store}
		h.SetMode(mode)
		if _, e := z.CreateHeader(h); e != nil {
			t.Fatal(e)
		}
		if e := z.Close(); e != nil {
			t.Fatal(e)
		}
		if archiveOK(b.Bytes(), 1) {
			t.Fatal("special or empty member accepted", mode)
		}
	}
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	for i := 0; i < 5001; i++ {
		if _, e := z.CreateHeader(&zip.FileHeader{Name: strings.Repeat("a", i%3+1) + "/"}); e != nil {
			t.Fatal(e)
		}
	}
	if e := z.Close(); e != nil {
		t.Fatal(e)
	}
	if archiveOK(b.Bytes(), 1) {
		t.Fatal("excess entries accepted")
	}
	// Corrupt a stored payload byte while preserving the central-directory receipt.
	var stored bytes.Buffer
	zw := zip.NewWriter(&stored)
	h := &zip.FileHeader{Name: "job.txt", Method: zip.Store}
	w, e := zw.CreateHeader(h)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = w.Write([]byte("unique-body")); e != nil {
		t.Fatal(e)
	}
	if e = zw.Close(); e != nil {
		t.Fatal(e)
	}
	data := stored.Bytes()
	at := bytes.Index(data, []byte("unique-body"))
	if at < 0 {
		t.Fatal("payload absent")
	}
	data[at] ^= 1
	if archiveOK(data, 1) {
		t.Fatal("CRC corruption accepted")
	}
}

func TestPublicCollectorCancelledBeforeNetwork(t *testing.T) {
	t.Setenv("GH_TOKEN", "")
	t.Setenv("GITHUB_TOKEN", "synthetic-test-token")
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	s, e := Collect(ctx, Options{Repo: "lab/repo", Output: filepath.Join(t.TempDir(), "result"), Timeout: time.Second, Concurrency: 1, MaxRuns: 1})
	if e == nil || !strings.Contains(e.Error(), "interrupted") || s.Origin != "github" || len(s.Runs) != 0 || len(s.Issues) == 0 {
		t.Fatal(s, e)
	}
	for _, i := range s.Issues {
		if strings.Contains(i.Kind+i.Locator, "synthetic-test-token") {
			t.Fatal("credential retained")
		}
	}
}
