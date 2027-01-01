package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"path/filepath"
	"slices"
	"strings"

	"github.com/trungvt1108/RunWitness/internal/model"
)

func verify(dir, path string) error {
	var source model.Source
	var report struct {
		Findings []struct {
			Run     int64
			Attempt int
			Verdict string
		}
		Gaps []struct{ Run int64 }
	}
	raw, err := model.Read(filepath.Join(dir, "source.json"), model.MaxFile)
	if err != nil || model.Decode(raw, &source) != nil || source.Validate() != nil || source.Origin != "github" {
		return errors.New("expected a valid GitHub collection")
	}
	raw, err = model.Read(filepath.Join(dir, "report.json"), model.MaxFile)
	if err != nil || json.Unmarshal(raw, &report) != nil {
		return errors.New("expected a valid report")
	}
	byID := map[int64]model.Run{}
	for _, run := range source.Runs {
		byID[run.ID] = run
	}
	ledger, err := model.Read(path, 128<<10)
	if err != nil {
		return err
	}
	records, err := parseLedger(bytes.NewReader(ledger), source.Repo)
	if err != nil {
		return err
	}
	mismatch := 0
	for _, r := range records {
		s := byID[r.Run]
		issues := inspect(r, s)
		execution, download, gaps := 0, 0, 0
		for _, finding := range report.Findings {
			if finding.Run != r.Run {
				continue
			}
			if finding.Verdict == "KNOWN_BAD_EXECUTION" {
				execution++
			}
			if finding.Verdict == "KNOWN_BAD_DOWNLOAD" {
				download++
			}
		}
		for _, gap := range report.Gaps {
			if gap.Run == r.Run {
				gaps++
			}
		}
		if r.Mode == "success" && execution == 0 {
			issues = append(issues, "review missing attribution for A")
		}
		if r.Mode == "composite" && execution != 0 {
			issues = append(issues, "unexpected A execution in B-only job")
		}
		if len(issues) > 0 {
			mismatch++
		}
		fmt.Printf("%d %-10s attempts=%d executions=%d download_verdicts=%d gaps=%d %s\n", r.Run, r.Mode, len(s.History), execution, download, gaps, strings.Join(issues, ", "))
	}
	if mismatch > 0 {
		return fmt.Errorf("%d runs need review", mismatch)
	}
	return nil
}

func parseLedger(reader io.Reader, repo string) ([]record, error) {
	scanner := bufio.NewScanner(reader)
	seen := map[int64]bool{}
	var rows []record
	for scanner.Scan() {
		var row record
		if err := json.Unmarshal(scanner.Bytes(), &row); err != nil {
			return nil, err
		}
		if !strings.EqualFold(repo, row.Repo) || row.Run < 1 || seen[row.Run] || !slices.Contains(modes, row.Mode) || !shaPattern.MatchString(row.Head) || len(rows) >= 100 {
			return nil, errors.New("invalid or duplicated dispatch ledger entry")
		}
		seen[row.Run] = true
		rows = append(rows, row)
	}
	if err := scanner.Err(); err != nil {
		return nil, err
	}
	if len(rows) == 0 {
		return nil, errors.New("empty dispatch ledger")
	}
	return rows, nil
}

func inspect(r record, s model.Run) []string {
	want := 1
	if r.Mode == "partial" || r.Mode == "full" {
		want = 2
	}
	if s.Attempts != want || len(s.History) != want {
		return []string{"attempt inventory mismatch"}
	}
	var issues []string
	if s.Head != r.Head {
		issues = append(issues, "revision mismatch")
	}
	for _, a := range s.History {
		active, failed, canceled := 0, 0, 0
		skipped, pre, post := false, false, false
		resolution, group := false, false
		if a.Archive == "" {
			issues = append(issues, "attempt archive unavailable")
		}
		for _, j := range a.Jobs {
			if j.Conclusion == "skipped" {
				continue
			}
			active++
			if j.Conclusion == "failure" {
				failed++
			}
			if j.Conclusion == "cancelled" {
				canceled++
			}
			if j.Status != "ok" || len(j.Steps) == 0 {
				issues = append(issues, "missing job observations")
			}
			for _, event := range j.Events {
				if strings.HasPrefix(strings.ToLower(event.Action), strings.ToLower(r.Repo)+"@") || strings.Contains(event.Action, "/probe@") {
					resolution = resolution || event.Kind == "resolve"
					group = group || event.Kind == "group"
				}
			}
			for _, step := range j.Steps {
				if strings.HasPrefix(step.Name, "Pre ") {
					pre = true
				}
				if strings.HasPrefix(step.Name, "Post ") {
					post = true
				}
				if strings.Contains(step.Name, "/probe@") && step.Conclusion == "skipped" {
					skipped = true
				}
			}
		}
		count := 1
		if r.Mode == "matrix" || r.Mode == "full" || r.Mode == "partial" {
			count = 2
		}
		// A partial rerun may include successful jobs in the attempt view.
		// Archive and per-job checks above remain independent.
		onlyFailed := r.Mode == "partial" && a.Number == 2 && active == 1
		if active != count && !onlyFailed {
			issues = append(issues, "active job count differs")
		}
		if r.Mode == "skip" && !skipped {
			issues = append(issues, "skipped probe step unavailable")
		}
		if r.Mode == "success" && (!pre || !post) {
			issues = append(issues, "pre or post boundary unavailable")
		}
		if r.Mode == "success" && (!resolution || !group) {
			issues = append(issues, "missing resolve or group marker")
		}
		if (r.Mode == "cancel" || r.Mode == "interrupt") && canceled == 0 {
			issues = append(issues, "cancelled job unavailable")
		}
		expectFailure := r.Mode == "failure" || r.Mode == "partial" && a.Number == 1
		if (failed > 0) != expectFailure {
			issues = append(issues, "failure metadata differs")
		}
	}
	return issues
}
