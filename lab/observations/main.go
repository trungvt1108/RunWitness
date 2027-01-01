// Command observations checks inert markers independently of the analysis parser.
// It is restricted to the disposable project and reads only verified job IDs.
package main

import (
	"bytes"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"log"
	"os"
	"os/exec"
	"strings"

	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
)

const repo = "trungvt1108/runwitness-lab"
const head = "d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e"
const alpha = "e8278af14e1e200cff784caff1dca7ca69a9520d"
const beta = "531aa0bad7cf4da04b74e687be54c34087d31651"

type entry struct {
	Repo, Mode, Head string
	Run              int64
}

func must(err error) {
	if err != nil {
		log.Fatal(err)
	}
}

func markers(j model.Job) (string, int) {
	if j.Conclusion == "skipped" {
		return "-", 0
	}
	path := fmt.Sprintf("repos/%s/actions/jobs/%d/logs", repo, j.ID)
	b, err := exec.Command("gh", "api", path, "--allow-escape-sequences").Output()
	if err != nil || model.Digest(b) != j.Digest {
		return "?", 1
	}
	var calls []string
	for line := range bytes.Lines(b) {
		_, s, ok := bytes.Cut(line, []byte(" "))
		if !ok {
			continue
		}
		switch string(bytes.TrimSpace(s)) {
		case "RunWitness synthetic main A":
			calls = append(calls, "A")
		case "RunWitness synthetic main B":
			calls = append(calls, "B")
		case "RunWitness synthetic nested step":
			calls = append(calls, "C")
		}
	}
	if len(calls) == 0 {
		return "-", 1
	}
	return strings.Join(calls, ""), 1
}

func expected(mode string, j model.Job) string {
	if j.Conclusion == "skipped" || mode == "skip" {
		return "-"
	}
	switch j.Name {
	case "retry":
		return "B"
	case "composite":
		return "C"
	case "repeat":
		return "ABA"
	}
	return "A"
}

func main() {
	if len(os.Args) != 4 {
		log.Fatal("usage: observations BUNDLE TRUSTED_DIGEST LEDGER")
	}
	c, e := bundle.Verify(os.Args[1], os.Args[2], true)
	must(e)
	if c.Source.Repo != repo || c.Source.Origin != "github" || !model.Hex.MatchString(os.Args[2]) {
		log.Fatal("lab scope mismatch")
	}
	data, e := model.Read(os.Args[3], 128<<10)
	must(e)
	modes := map[int64]string{}
	for line := range bytes.Lines(data) {
		var item entry
		must(json.Unmarshal(line, &item))
		if item.Repo != repo || item.Head != head || modes[item.Run] != "" {
			log.Fatal("unexpected dispatch")
		}
		modes[item.Run] = item.Mode
	}
	if len(modes) != len(c.Source.Runs) {
		log.Fatal("run census differs")
	}
	w := csv.NewWriter(os.Stdout)
	must(w.Write(strings.Fields("run attempt job mode name outcome expected markers handler_A_expectation observed_main_A observed_pre_A observed_main_B historical_sha_wanted historical_sha_found main_step_numbers gaps log_sha256 wall_ms oracle_requests result")))
	for _, r := range c.Source.Runs {
		mode := modes[r.ID]
		if mode == "" || r.Head != head || len(r.History) != r.Attempts {
			log.Fatal("unmatched run or attempt")
		}
		for _, a := range r.History {
			for _, j := range a.Jobs {
				truth, n := markers(j)
				want := expected(mode, j)
				var seen, stageA, stageB int
				var steps, hashes, gaps []string
				for _, g := range c.Report.Gaps {
					if (g.Run == 0 || g.Run == r.ID) && (g.Attempt == 0 || g.Attempt == a.Number) && (g.Job == 0 || g.Job == j.ID) {
						gaps = append(gaps, g.Kind)
					}
				}
				for _, f := range c.Report.Findings {
					if f.Run != r.ID || f.Attempt != a.Number || f.Job != j.ID {
						continue
					}
					if f.Stage == "main" && f.Execution == "OBSERVED" {
						steps = append(steps, fmt.Sprint(f.Step))
						hashes = append(hashes, f.SHA)
						if f.SHA == beta {
							stageB++
						}
					}
					if f.Verdict == "KNOWN_BAD_EXECUTION" {
						switch f.Stage {
						case "main":
							seen++
						case "pre":
							stageA++
						}
					}
				}
				result := "AGREE"
				switch {
				case truth == "?" || want != truth:
					result = "UNCONFIRMED"
				case seen > strings.Count(truth, "A") || stageB > strings.Count(truth, "B"):
					result = "EXCESS"
				case seen < strings.Count(truth, "A") || stageB < strings.Count(truth, "B"):
					result = "UNRESOLVED"
				case len(gaps) > 0:
					result = "COUNT_AGREES_WITH_GAPS"
				}
				var pins []string
				for _, kind := range want {
					switch kind {
					case 'A':
						pins = append(pins, alpha)
					case 'B', 'C':
						pins = append(pins, beta)
					}
				}
				duration := "unknown"
				if !model.Time(j.Start).IsZero() && !model.Time(j.End).Before(model.Time(j.Start)) {
					duration = fmt.Sprint(model.Time(j.End).Sub(model.Time(j.Start)).Milliseconds())
				}
				must(w.Write([]string{fmt.Sprint(r.ID), fmt.Sprint(a.Number), fmt.Sprint(j.ID), mode, j.Name, j.Conclusion, want, truth, fmt.Sprint(strings.Count(want, "A")), fmt.Sprint(seen), fmt.Sprint(stageA), fmt.Sprint(stageB), strings.Join(pins, "|"), strings.Join(hashes, "|"), strings.Join(steps, "|"), strings.Join(gaps, "|"), j.Digest, duration, fmt.Sprint(n), result}))
				w.Flush()
				must(w.Error())
			}
		}
	}
}
