package main

import (
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

type github struct {
	repo, token string
	transport   http.RoundTripper
}
type request func(context.Context, string, string, any, any) error

func (g github) call(ctx context.Context, method, path string, input, result any) (err error) {
	var b bytes.Buffer
	if input != nil {
		if err := json.NewEncoder(&b).Encode(input); err != nil {
			return err
		}
	}
	req, err := http.NewRequestWithContext(ctx, method, "https://api.github.com/repos/"+g.repo+"/"+path, &b)
	if err != nil {
		return errors.New("cannot construct request")
	}
	req.Header.Set("Authorization", "Bearer "+g.token)
	req.Header.Set("X-GitHub-Api-Version", "2026-03-10")
	req.Header.Set("Accept", "application/vnd.github+json")
	req.Header.Set("Content-Type", "application/json")
	client := http.Client{Transport: g.transport, Timeout: 30 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	resp, err := client.Do(req)
	if err != nil {
		return errors.New("GitHub request interrupted, check run history before retrying")
	}
	defer func() { err = errors.Join(err, resp.Body.Close()) }()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return fmt.Errorf("%s %s returned %d", method, path, resp.StatusCode)
	}
	if result != nil {
		return json.NewDecoder(io.LimitReader(resp.Body, 1<<20)).Decode(result)
	}
	return nil
}

func (o options) preflight(ctx context.Context, call request) error {
	check := func(path, ref string, want []byte) error {
		var file struct{ Content, Type string }
		if err := call(ctx, "GET", "contents/"+path+"?ref="+ref, nil, &file); err != nil {
			return err
		}
		body, err := base64.StdEncoding.DecodeString(file.Content)
		normalize := func(b []byte) []byte { return bytes.ReplaceAll(b, []byte("\r\n"), []byte("\n")) }
		if err != nil || file.Type != "file" || !bytes.Equal(normalize(body), normalize(want)) {
			return fmt.Errorf("reviewed file mismatch at %s", path)
		}
		return nil
	}
	for _, ref := range []string{o.a, o.b} {
		for _, path := range []string{"probe/action.yml", "probe/pre.js", "probe/main.js", "probe/post.js", "composite/action.yml"} {
			data, err := templates.ReadFile(path)
			if err != nil {
				return err
			}
			if ref == o.b && path == "probe/main.js" {
				data = bytes.ReplaceAll(data, []byte("synthetic main A"), []byte("synthetic main B"))
			}
			if err := check(path, ref, data); err != nil {
				return err
			}
		}
	}
	files, err := o.files()
	if err != nil {
		return err
	}
	for path, data := range files {
		if err := check(path, o.head, data); err != nil {
			return err
		}
	}
	return nil
}

func (o options) dispatch(ctx context.Context, call request, pause time.Duration) error {
	if err := o.preflight(ctx, call); err != nil {
		return err
	}
	ledger, err := os.OpenFile(o.ledger, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return err
	}
	for i := 0; i < o.count; i++ {
		err = o.once(ctx, call, ledger, modes[i%len(modes)], pause)
		if err != nil {
			break
		}
	}
	return errors.Join(err, ledger.Close())
}

func (o options) once(ctx context.Context, call request, ledger *os.File, mode string, pause time.Duration) error {
	var branch struct{ SHA string }
	if err := call(ctx, "GET", "commits/main", nil, &branch); err != nil {
		return err
	}
	if branch.SHA != o.head {
		return errors.New("main no longer matches reviewed head")
	}
	var dispatch struct {
		Run int64 `json:"workflow_run_id"`
	}
	input := map[string]any{"ref": "main", "inputs": map[string]string{"mode": mode}}
	workflow := "lab.yml"
	if mode == "reuse" {
		workflow = "reuse.yml"
		delete(input, "inputs")
	}
	if err := call(ctx, "POST", "actions/workflows/"+workflow+"/dispatches", input, &dispatch); err != nil {
		return err
	}
	if dispatch.Run < 1 {
		return errors.New("dispatch returned no run ID, inspect Actions history")
	}
	fmt.Printf("Dispatched %s run %d\n", mode, dispatch.Run)
	if err := json.NewEncoder(ledger).Encode(record{o.repo, dispatch.Run, mode, o.head}); err != nil {
		return err
	}
	if err := ledger.Sync(); err != nil {
		return err
	}
	run := fmt.Sprintf("actions/runs/%d", dispatch.Run)
	ctx, cancel := context.WithTimeout(ctx, 20*time.Minute)
	defer cancel()
	attempt := 1
	canceled := false
	for {
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(pause):
		}
		var state struct {
			Attempt            int    `json:"run_attempt"`
			Head               string `json:"head_sha"`
			Status, Conclusion string
		}
		if err := call(ctx, "GET", run, nil, &state); err != nil {
			return err
		}
		if state.Head != o.head || state.Attempt > attempt {
			return errors.New("unexpected revision or external rerun")
		}
		if state.Attempt < attempt {
			continue
		}
		if (mode == "cancel" || mode == "interrupt") && !canceled && state.Status == "in_progress" {
			var progress struct {
				Jobs []struct {
					Steps []struct{ Name, Status string }
				}
			}
			if err := call(ctx, "GET", run+"/attempts/1/jobs?per_page=100", nil, &progress); err != nil {
				return err
			}
			waiting := false
			for _, job := range progress.Jobs {
				for _, step := range job.Steps {
					if (mode == "cancel" && step.Name == "Wait for cancellation" || mode == "interrupt" && step.Name == "Cancel during main") && step.Status == "in_progress" {
						waiting = true
					}
				}
			}
			if !waiting {
				continue
			}
			if err := call(ctx, "POST", run+"/cancel", nil, nil); err != nil {
				return err
			}
			canceled = true
		}
		if state.Status != "completed" {
			continue
		}
		expected := "success"
		if mode == "failure" || mode == "partial" && attempt == 1 {
			expected = "failure"
		}
		if mode == "cancel" || mode == "interrupt" {
			expected = "cancelled"
		}
		if state.Conclusion != expected {
			return fmt.Errorf("unexpected run conclusion, expected %s at attempt %d", expected, attempt)
		}
		if attempt == 2 || mode != "full" && mode != "partial" {
			return nil
		}
		route := run + "/rerun"
		if mode == "partial" {
			route += "-failed-jobs"
		}
		if err := call(ctx, "POST", route, nil, nil); err != nil {
			return err
		}
		attempt++
	}
}
