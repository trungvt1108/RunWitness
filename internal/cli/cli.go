package cli

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/collector"
	"github.com/trungvt1108/RunWitness/internal/model"
	"github.com/trungvt1108/RunWitness/internal/parser"
	"github.com/trungvt1108/RunWitness/internal/reporting"
	"io"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"time"
)

const help = `RunWitness · GitHub Actions incident triage and offline evidence verification.

  version | doctor | demo [--output DIR]
  incidents list | incidents validate FILE
  scan | collect --repo OWNER/REPO [--incident ID|FILE] [--output DIR]
     [--since RFC3339] [--until RFC3339] [--timeout 10m] [--concurrency 4]
     [--attempt-since RFC3339] [--attempt-until RFC3339] [--lookback 720h]
     [--request-budget 5000] [--archive] [--resume] [--max-runs 100]
  import INPUT.json --incident FILE --output DIR  (closed fixture inventory)
    --step-model --json  conditional API dispatch estimate for offline research
  analyze DIR [--incident ID|FILE] [--output NEWDIR]
  report DIR | export DIR --format json|html|markdown|text [--output FILE]
  triage DIR [--json]
  explain LEAD_ID|FINDING_ID --bundle DIR
  coverage DIR | gaps DIR | verify DIR [--strict] [--digest SHA256]
  compare BASE_DIR CANDIDATE_DIR

Created filters and attempt filters are exclusive. Attempt bounds include both endpoints.
--lookback limits parent discovery and records an inventory gap.
Global flags  --json  --quiet  --offline  --no-color  --verbose  --debug
Collection reads GH_TOKEN or GITHUB_TOKEN. No network in other commands.
Exit 0 success, 1 alert, 2 incomplete, 3 both, 4 invalid evidence,
5 usage, 6 collection failure, 7 internal or output failure.`

type Options = collector.Options
type Fetch func(context.Context, Options) (model.Source, error)

func Run(ctx context.Context, args []string, out, errout io.Writer, fetch Fetch) int {
	var o Options
	var incident, dir, digest, format string
	var stepModel, quiet, asJSON, strict, offline, plain, verbose, debug bool
	fs := flag.NewFlagSet("runwitness", flag.ContinueOnError)
	fs.SetOutput(io.Discard)
	for k, dst := range map[string]*string{"repo": &o.Repo, "since": &o.Since, "until": &o.Until, "output": &o.Output, "incident": &incident, "bundle": &dir, "digest": &digest, "format": &format} {
		fs.StringVar(dst, k, "", "")
	}
	for k, dst := range map[string]*bool{"json": &asJSON, "no-color": &plain, "strict": &strict, "quiet": &quiet, "offline": &offline, "archive": &o.Archive, "resume": &o.Resume, "verbose": &verbose, "debug": &debug} {
		fs.BoolVar(dst, k, false, "")
	}
	fs.BoolVar(&stepModel, "step-model", false, "")
	fs.StringVar(&o.AttemptSince, "attempt-since", "", "")
	fs.StringVar(&o.AttemptUntil, "attempt-until", "", "")
	fs.DurationVar(&o.Lookback, "lookback", 0, "")
	fs.IntVar(&o.Budget, "request-budget", 5000, "")
	fs.IntVar(&o.Concurrency, "concurrency", 4, "")
	fs.IntVar(&o.MaxRuns, "max-runs", 100, "")
	fs.DurationVar(&o.Timeout, "timeout", 10*time.Minute, "")
	fail := func(code int, e error) int {
		if asJSON || slices.Contains(args, "--json") {
			_, _ = errout.Write(reporting.JSON(map[string]any{"exit": code, "error": e.Error()}))
		} else {
			_, _ = fmt.Fprintln(errout, "runwitness:", e)
		}
		return code
	}
	usage := func() int {
		return fail(5, errors.New("invalid arguments, check --help for flags. Try runwitness demo for an offline case"))
	}
	var pos, flags []string
	for i := 0; i < len(args); i++ {
		s := args[i]
		if s == "--help" || s == "-h" {
			_, _ = fmt.Fprintln(out, help)
			return 0
		}
		if !strings.HasPrefix(s, "-") {
			pos = append(pos, s)
			continue
		}
		flags = append(flags, s)
		k, _, eq := strings.Cut(strings.TrimLeft(s, "-"), "=")
		f := fs.Lookup(k)
		if f == nil {
			return usage()
		}
		if _, b := f.Value.(interface{ IsBoolFlag() bool }); !b && !eq {
			i++
			if i == len(args) || strings.HasPrefix(args[i], "--") {
				return usage()
			}
			flags = append(flags, args[i])
		}
	}
	if len(args) == 0 {
		_, _ = fmt.Fprintln(out, help)
		return 0
	}
	if fs.Parse(flags) != nil || len(pos) == 0 || digest != "" && !model.Hex.MatchString(digest) {
		return usage()
	}
	cmd := pos[0]

	n := len(pos)
	network := cmd == "collect" || cmd == "scan"
	invalid := false
	fs.Visit(func(f *flag.Flag) {
		switch f.Name {
		case "json", "offline", "quiet", "no-color", "debug", "verbose":
		case "step-model":
			invalid = invalid || cmd != "import" || !asJSON || quiet
		case "output":
			invalid = invalid || (!network && !slices.Contains([]string{"export", "report", "demo", "analyze", "import"}, cmd))
		case "format":
			invalid = invalid || cmd != "export" && cmd != "report"
		case "bundle":
			invalid = invalid || cmd != "explain"
		case "incident":
			invalid = invalid || (!network && cmd != "import" && cmd != "analyze")
		case "strict", "digest":
			invalid = invalid || cmd != "verify" || f.Name == "digest" && digest == ""
		default:
			invalid = invalid || !network
		}
	})
	if invalid {
		return usage()
	}
	if debug || verbose {
		_, _ = fmt.Fprintf(errout, "RunWitness %s offline=%t\n", model.Version, !network || offline)
	}
	emit := func(v any, text string) int {
		if quiet {
			return 0
		}
		var e error
		if asJSON || text == "" {
			_, e = out.Write(reporting.JSON(v))
		} else {
			_, e = fmt.Fprintln(out, reporting.Plain(strings.TrimSpace(text)))
		}
		if e != nil {
			return fail(7, errors.New("output failed"))
		}
		return 0
	}
	show := func(c bundle.Case) int {
		if c.Digest != "" {
			_, _ = fmt.Fprintln(errout, "Manifest SHA-256", c.Digest)
		}
		if debug || verbose {
			_, _ = fmt.Fprintf(errout, "%d runs, %d evidence records, %d API requests\n", len(c.Source.Runs), len(c.Report.Evidence), c.Source.Requests)
		}
		if e := emit(c.Report, reporting.Summary(c.Report)); e != 0 {
			return e
		}
		return c.Report.Code()
	}
	var c bundle.Case
	var e error
	switch cmd {
	case "version", "doctor":
		if n != 1 {
			return usage()
		}
		if cmd == "version" {
			return emit(model.Version, "runwitness "+model.Version)
		}
		for _, id := range incidents.List() {
			if _, e = incidents.Load(id); e != nil {
				return fail(4, e)
			}
		}
		return emit(map[string]any{"os": runtime.GOOS, "arch": runtime.GOARCH, "version": model.Version, "packs": incidents.List()}, fmt.Sprintf("%s/%s · %d incident definitions validated · offline ready\nTry runwitness demo --offline. Collection needs Actions and Contents read access.", runtime.GOOS, runtime.GOARCH, len(incidents.List())))
	case "incidents":
		if n == 2 && pos[1] == "list" {
			return emit(incidents.List(), strings.Join(incidents.List(), "\n"))
		}
		if n != 3 || pos[1] != "validate" {
			return usage()
		}
		p, e := incidents.Load(pos[2])
		if e != nil {
			return fail(4, e)
		}
		return emit(p, "Valid definition "+p.ID)
	case "demo":
		if n != 1 {
			return usage()
		}
		c, e = demo(o.Output)
		if e != nil {
			return fail(7, e)
		}
		if !quiet {
			_, _ = fmt.Fprintln(errout, "Synthetic demo · earlier attempt, skipped step, missing log, conflicting resolutions. Trusted digest rejected the edited copy.")
		}
		if x := show(c); x == 7 {
			return x
		}
		return 0
	case "import", "scan", "collect":
		if network {
			if e := o.ValidateBounds(); e != nil {
				return fail(5, e)
			}
		}
		if network && (o.Budget <= 0 || o.Budget > 100000 || n != 1 || offline || !model.ValidRepo(o.Repo) || o.Timeout <= 0 || o.Concurrency < 1 || o.Concurrency > 16 || o.MaxRuns < 1 || o.MaxRuns > 10000 || o.Since != "" && model.Time(o.Since).IsZero() || o.Until != "" && (model.Time(o.Until).IsZero() || model.Time(o.Since).After(model.Time(o.Until)))) {
			return usage()
		}
		if cmd == "import" && (n != 2 || o.Output == "" || incident == "") {
			return usage()
		}
		if incident == "" {
			incident = "tj-actions-2025"
		}
		p, e := incidents.Load(incident)
		if e != nil {
			return fail(4, e)
		}
		var src model.Source
		if network {
			if o.Output == "" {
				o.Output = "evidence"
			}
			if fetch == nil {
				return fail(6, errors.New("collection unavailable, use demo offline or check the GitHub connection"))
			}
			src, e = fetch(ctx, o)
			if e != nil {
				return fail(6, e)
			}
		} else {
			data, err := model.Read(pos[1], model.MaxFile)
			if err != nil {
				return fail(4, err)
			}
			src, e = parser.Import(data)
			if e != nil {
				return fail(4, e)
			}
		}
		c, e = bundle.Save(o.Output, src, p)
		if e != nil {
			return fail(7, e)
		}
		if stepModel {
			_, _ = fmt.Fprintln(errout, "Manifest SHA-256", c.Digest)
			projection := struct {
				analysis.Report
				Main        string `json:"main_decision"`
				Conditional string `json:"conditional_main_dispatch"`
				Assumptions string `json:"step_model"`
			}{c.Report, analysis.ProjectMain(src, p), analysis.ConditionalMain(src, p), "Unverified conditional dispatch estimate. Forensic main_decision uses the same sufficiency policy as decision. Conditional result for a closed direct declaration inventory. Assumes genuine setup metadata and successful or failed service steps imply dispatch. Not an observation of code entry. Outside the forensic bundle."}
			if code := emit(projection, ""); code != 0 {
				return code
			}
			return c.Report.Code()
		}
		code := show(c)
		if network && len(src.Runs) == 0 && len(src.Issues) > 0 {
			return 6
		}
		return code
	case "compare":
		if n != 3 {
			return usage()
		}
		a, e := bundle.Verify(pos[1], "", true)
		if e != nil {
			return fail(4, e)
		}
		b, e := bundle.Verify(pos[2], "", true)
		if e != nil {
			return fail(4, e)
		}
		return emit(map[string]any{"baseline": a.Report, "candidate": b.Report, "gap_delta": len(b.Report.Gaps) - len(a.Report.Gaps), "finding_delta": len(b.Report.Findings) - len(a.Report.Findings)}, "Baseline\n"+reporting.Summary(a.Report)+"Candidate\n"+reporting.Summary(b.Report))
	case "explain", "verify", "report", "export", "coverage", "gaps", "triage", "analyze":
		if n != 2 {
			return usage()
		}
		if cmd != "explain" {
			dir = pos[1]
		}
		if dir == "" || !outside(dir, o.Output) {
			return usage()
		}
		c, e = bundle.Verify(dir, digest, strict || cmd != "verify")
		if e != nil {
			return fail(4, e)
		}
	default:
		return usage()
	}
	r := c.Report
	switch cmd {
	case "verify":
		status := "self-consistent"
		if digest != "" {
			status = "trusted digest matched"
		}
		return emit(map[string]string{"verification": status, "trust_boundary": "Offline projection replay. No authentication of the original runner.", "digest": c.Digest, "completeness": r.Completeness}, status+" · "+c.Digest+" · "+r.Completeness+"\nUse --strict --digest with a hash retained independently of this directory.")
	case "triage":
		return emit(map[string]any{"leads": r.Leads, "triage_counts": r.TriageCounts, "triage_definitions": r.TriageDefinitions, "decision": r.Decision, "evidence_policy": r.EvidencePolicy}, reporting.Triage(r))
	case "coverage":
		return emit(r.Coverage, "")
	case "gaps":
		return emit(r.Gaps, "")
	case "explain":
		for _, lead := range r.Leads {
			if lead.ID != pos[1] {
				continue
			}
			var records []analysis.Evidence
			var findings []analysis.Finding
			var gaps []analysis.Gap
			for _, ev := range r.Evidence {
				if slices.Contains(lead.Evidence, ev.ID) || slices.Contains(lead.Counter, ev.ID) {
					records = append(records, ev)
				}
			}
			for _, f := range r.Findings {
				if slices.Contains(lead.Findings, f.ID) {
					findings = append(findings, f)
				}
			}
			for _, gap := range r.Gaps {
				if slices.Contains(lead.GapIDs, gap.ID) {
					gaps = append(gaps, gap)
				}
			}
			return emit(map[string]any{"lead": lead, "findings": findings, "records": records, "gaps": gaps, "incident": c.Pack}, "")
		}
		for _, f := range r.Findings {
			if f.ID == pos[1] {
				var records []analysis.Evidence
				for _, ev := range r.Evidence {
					if slices.Contains(f.Evidence, ev.ID) || slices.Contains(f.Counter, ev.ID) {
						records = append(records, ev)
					}
				}
				return emit(map[string]any{"finding": f, "records": records, "incident": c.Pack}, "")
			}
		}
		return fail(5, errors.New("lead or finding not found in this bundle, copy an ID from triage --json or report --format json"))
	case "analyze":
		if incident != "" {
			c.Pack, e = incidents.Load(incident)
			if e != nil {
				return fail(4, e)
			}
			c.Report = analysis.Analyze(c.Source, c.Pack)
			c.Digest = ""
		}
		if o.Output != "" {
			c, e = bundle.Save(o.Output, c.Source, c.Pack)
			if e != nil {
				return fail(7, e)
			}
		}
		return show(c)
	}
	if format == "" {
		format = "text"
		if cmd == "export" {
			format = "json"
		}
	}
	if asJSON {
		format = "json"
	}
	var b []byte
	switch format {
	case "json":
		b = reporting.JSON(r)
	case "text":
		b = []byte(reporting.Summary(r))
	case "html":
		b = reporting.HTML(r)
	case "markdown":
		b = reporting.Markdown(r)
	default:
		return usage()
	}
	if o.Output != "" {
		e = bundle.Exclusive(o.Output, b)
	} else if !quiet {
		_, e = out.Write(b)
	}
	if e != nil {
		return fail(7, errors.New("output failed, check destination"))
	}
	return 0
}

// Compare resolved parents as well as the raw path so an export cannot add
// an unexpected member to the strict bundle it just authenticated.
func outside(dir, dest string) bool {
	if dest == "" {
		return true
	}
	root, err := filepath.EvalSymlinks(dir)
	if err != nil {
		return true
	} // verify reports the invalid bundle
	parent, err := filepath.EvalSymlinks(filepath.Dir(dest))
	if err != nil {
		return false
	}
	a, err := filepath.Abs(root)
	if err != nil {
		return false
	}
	b, err := filepath.Abs(parent)
	if err != nil {
		return false
	}
	path, err := filepath.Rel(a, b)
	return err != nil || !filepath.IsLocal(path)
}
