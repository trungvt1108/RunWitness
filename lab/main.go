// Command lab prepares the disposable lab, schedules a bounded series of runs
// only with explicit opt-in, or compares observations against a local ledger.
package main

import (
	"context"
	"embed"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

//go:embed workflows probe composite
var templates embed.FS
var modes = []string{"success", "skip", "failure", "cancel", "partial", "full", "matrix", "reuse", "composite", "repeat", "interrupt", "revision"}
var shaPattern = regexp.MustCompile("^[a-f0-9]{40}$")
var repoPattern = regexp.MustCompile("^[a-zA-Z0-9][a-zA-Z0-9-]*/[a-zA-Z0-9][a-zA-Z0-9_.-]*$")

type options struct {
	repo, a, b, head, ledger, out, check, confirm string
	count                                         int
}

type record struct {
	Repo string `json:"repo"`
	Run  int64  `json:"run"`
	Mode string `json:"mode"`
	Head string `json:"head"`
}

func main() {
	var o options
	flag.StringVar(&o.repo, "repo", "", "dedicated test repository OWNER/NAME")
	flag.StringVar(&o.a, "a", "", "first approved action commit")
	flag.StringVar(&o.b, "b", "", "second approved action commit")
	flag.StringVar(&o.head, "head", "", "reviewed main commit containing both workflows")
	flag.IntVar(&o.count, "count", 50, "dispatches, 1–100")
	flag.StringVar(&o.out, "out", "", "prepare workflows and incident in a new local directory")
	flag.StringVar(&o.check, "check", "", "compare a verified bundle with the dispatch ledger offline")
	flag.StringVar(&o.ledger, "ledger", "dispatch.jsonl", "new local ledger for dispatch or existing ledger for check")
	flag.StringVar(&o.confirm, "execute", "", "start live runs only when set to the exact approved OWNER/NAME")
	flag.Parse()
	if flag.NArg() != 0 {
		flag.Usage()
		os.Exit(2)
	}
	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt)
	defer cancel()
	if err := o.run(ctx); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func (o options) run(ctx context.Context) error {
	if o.count < 1 || o.count > 100 {
		return errors.New("count must be 1–100")
	}
	if o.check != "" {
		if o.out != "" || o.confirm != "" {
			return errors.New("check is offline and exclusive")
		}
		return verify(o.check, o.ledger)
	}
	if o.out == "" && o.confirm == "" {
		fmt.Printf("Dry run only. %d dispatches, rotating through %s. No requests sent.\n", o.count, strings.Join(modes, ", "))
		return nil
	}
	if !repoPattern.MatchString(o.repo) || !shaPattern.MatchString(o.a) || !shaPattern.MatchString(o.b) || o.a == o.b {
		return errors.New("provide a lab repository and two distinct lowercase full commit IDs")
	}
	if o.out != "" {
		if o.confirm != "" {
			return errors.New("prepare and execute are separate operations")
		}
		return o.prepare()
	}
	if o.confirm != o.repo || !shaPattern.MatchString(o.head) {
		return errors.New("live dispatch requires the approved main SHA and exact repo confirmation")
	}
	token := os.Getenv("GH_TOKEN")
	if token == "" {
		return errors.New("set GH_TOKEN for authorized live dispatch")
	}
	return o.dispatch(ctx, github{repo: o.repo, token: token}.call, 5*time.Second)
}

func (o options) files() (map[string][]byte, error) {
	files := map[string][]byte{}
	for _, file := range []string{"lab.yml", "call.yml", "reuse.yml"} {
		body, err := templates.ReadFile("workflows/" + file)
		if err != nil {
			return nil, err
		}
		files[".github/workflows/"+file] = []byte(strings.NewReplacer("LAB_REPO", o.repo, "SHA_A", o.a, "SHA_B", o.b).Replace(string(body)))
	}
	return files, nil
}

func (o options) prepare() error {
	files, err := o.files()
	if err != nil {
		return err
	}
	incident := map[string]any{
		"version": "1", "id": "lab-probe", "title": "Synthetic probe only",
		"description": "A deliberately benign test commit marks the first revision only.",
		"components":  []map[string]any{{"repo": strings.ToLower(o.repo), "path": "probe", "shas": []string{o.a}, "refs": []string{o.a}}},
		"start":       "", "end": "", "advisories": []string{"LAB"}, "sources": []string{"https://github.com/" + o.repo + "/commit/" + o.a},
		"verified": time.Now().UTC().Format(time.DateOnly), "confidence": "verified", "limitations": "Synthetic marker confined to this disposable repository. No threat claim.",
	}
	data, err := json.MarshalIndent(incident, "", "  ")
	if err != nil {
		return err
	}
	files["synthetic.json"] = append(data, '\n')
	if err := os.Mkdir(o.out, 0700); err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Join(o.out, ".github", "workflows"), 0700); err != nil {
		return err
	}
	for name, body := range files {
		if err := os.WriteFile(filepath.Join(o.out, name), body, 0600); err != nil {
			return err
		}
	}
	fmt.Println("Prepared three workflows and a synthetic incident locally. Review before use.")
	return nil
}
