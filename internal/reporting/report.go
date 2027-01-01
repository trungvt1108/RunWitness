package reporting

import (
	"bytes"
	"encoding/json"
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"html"
	"html/template"
	"strings"
	"unicode"
)

func JSON(v any) []byte {
	b, e := json.Marshal(v)
	if e != nil {
		panic(e)
	}
	return append(b, '\n')
}
func Plain(s string) string {
	return strings.Map(func(c rune) rune {
		if c != '\n' && !unicode.IsPrint(c) {
			return ' '
		}
		return c
	}, s)
}
func Triage(r analysis.Report) string {
	var b strings.Builder
	fmt.Fprintf(&b, "Investigation queue %d leads | forensic %s | %s\n", len(r.Leads), r.Decision, r.Completeness)
	for i, l := range r.Leads {
		if i == 50 {
			fmt.Fprintln(&b, "More queue items in triage --json.")
			break
		}
		fmt.Fprintf(&b, "%s  %s  run %d.%d job %d step %d stage %s\n  %s @ %s\n  %s\n", l.ID, l.Priority, l.Run, l.Attempt, l.Job, l.Step, l.Stage, l.Action, l.SHA, l.Next)
	}
	if len(r.Leads) == 0 {
		fmt.Fprintln(&b, "No IOC investigation leads in the supplied evidence. Review gaps and scope before drawing conclusions.")
	}
	return Plain(b.String())
}

func Summary(r analysis.Report) string {
	var b strings.Builder
	fmt.Fprintf(&b, "RunWitness  %s  ·  %s  ·  %s\n%s / %s   %d gaps   %d requests\n", r.Repo, r.Incident, r.Origin, r.Verdict, r.Completeness, len(r.Gaps), r.Requests)
	fmt.Fprintf(&b, "Incident decision %s  ·  Target %s  ·  Job outcomes %d\n", r.Decision, r.Target, len(r.Jobs))
	fmt.Fprintln(&b, r.EvidencePolicy)
	b.WriteString(Triage(r))
	for _, key := range []string{"sha_matches", "reported_main", "reported_pre", "reported_post", "authenticated", "scoped_exclusions", "unresolved", "missing_attempts", "missing_logs", "nested_gaps", "conflicts"} {
		metric := r.TriageCounts[key]
		fmt.Fprintf(&b, "  %s %d/%d (%s)\n", key, metric.Observed, metric.Expected, metric.Status)
	}
	if r.Inventory != nil {
		fmt.Fprintf(&b, "Inventory %s · %s to %s · %d/%d API requests · %d reused runs\n", r.Inventory.Filter, r.Since, r.Until, r.Requests, r.Inventory.Budget, r.Inventory.ResumeHits)
	}
	for i, f := range r.Findings {
		if i >= 20 {
			fmt.Fprintln(&b, "More findings in report.json")
			break
		}
		fmt.Fprintf(&b, "%s  run %d.%d  job %d  step %d  %s  %s\n", f.ID, f.Run, f.Attempt, f.Job, f.Step, f.Action, f.Verdict)
		fmt.Fprintf(&b, "  %s · stage %s · step %s · %s\n", f.Execution, f.Stage, f.StepStatus, f.Next)
	}
	for i, g := range r.Gaps {
		if i == 5 {
			fmt.Fprintln(&b, "Use gaps for the complete list.")
			break
		}
		fmt.Fprintf(&b, "  gap  %s %s %s %s %s\n", g.ID, g.Scope, g.Kind, g.Locator, g.Recovery)
	}
	return Plain(b.String())
}
func Markdown(r analysis.Report) []byte {
	// Indented JSON blocks keep attacker-controlled Markdown inert.
	var b strings.Builder
	b.WriteString("# RunWitness investigation\n\n")
	for _, line := range strings.Split(Summary(r), "\n") {
		fmt.Fprintln(&b, "    "+html.EscapeString(line))
	}
	block := func(title string, v any) {
		fmt.Fprintf(&b, "\n## %s\n\n", title)
		data, _ := json.MarshalIndent(v, "    ", "  ")
		b.WriteString("    ")
		b.Write(data)
		b.WriteString("\n")
	}
	block("Investigation leads", r.Leads)
	block("Triage counts", r.TriageCounts)
	block("Count definitions", r.TriageDefinitions)
	block("Scope and limitations", []string{r.Collected, r.Since, r.Until, r.Limitations})
	block("Inventory bounds", r.Inventory)
	block("Scope notes", r.Boundaries)
	block("Jobs and invocation evidence", r.Jobs)
	block("Coverage", r.Coverage)
	block("Findings and next steps", r.Findings)
	block("Potential exposure", r.Exposure)
	block("Missing or conflicting evidence", r.Gaps)
	block("Timeline by source", r.Evidence)
	b.WriteString("\n## Verification\n\nRun runwitness verify on the original bundle with --strict and an independently retained --digest.\n")
	return []byte(b.String())
}

var page = template.Must(template.New("report").Parse(`<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>RunWitness · {{.Repo}}</title>
<style>body{font:16px/1.55 system-ui,sans-serif;color:#17283d;max-width:68rem;padding:2vw;margin:auto;overflow-wrap:anywhere}header{border-top:6px solid #176759}small,dt{color:#465e71}h1{line-height:1.12}h2{margin-top:2em;border-bottom:1px solid #9db2bd}article{padding:1rem 0;border-bottom:1px solid #d5e2e6}a{color:#09635b}code{background:#edf4f5;padding:.12em}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #d5e2e6;text-align:left;padding:.5em}summary{cursor:pointer}p{max-width:85ch}@media(max-width:540px){td,th{font-size:.82em;padding:.25em}body{padding:1em}}</style>
<header><p>RunWitness / {{.Origin}} · {{.Tool}}</p><h1>{{.Repo}}</h1><strong>{{.Verdict}} / {{.Completeness}}</strong>
<p>{{.Incident}} · collected {{.Collected}} · {{.Requests}} requests<br>{{if .Inventory}}{{.Inventory.Filter}} range{{else}}Run creation range{{end}} {{if .Since}}{{.Since}}{{else}}unbounded{{end}} to {{if .Until}}{{.Until}}{{else}}unbounded{{end}}.</p><p>{{.EvidencePolicy}}</p><p>{{.Limitations}}</p><p>{{.Decision}} · target {{.Target}}</p>{{range .Boundaries}}<p>{{.}}</p>{{end}}</header>
<nav><a href="#leads">Investigation leads ({{len .Leads}})</a> | <a href="#findings">Findings ({{len .Findings}})</a> · <a href="#gaps">Gaps ({{len .Gaps}})</a> · <a href="#events">Timeline</a></nav>
<h2 id="leads">Investigation queue</h2>
{{range .Leads}}<article id="{{.ID}}"><small>{{.ID}} | {{.Priority}}</small><h3>{{.Action}}</h3><p>{{.Workflow}} | run {{.Run}}.{{.Attempt}} | job {{.Job}} | step {{.Step}} | {{.Stage}}</p><p>Reported revision <code>{{.SHA}}</code> | {{.IOCMatch}} | {{.Source}} | {{.SourceTrust}}</p><p>{{.Next}}</p><details><summary>Attribution uncertainty and collection gaps</summary>{{range .Uncertainty}}<p>{{.}}</p>{{end}}<p>Gap IDs {{.GapIDs}}</p><p>Counterevidence {{.Counter}}</p></details>{{range .Evidence}}<a href="#{{.}}">{{.}}</a> {{end}}</article>{{else}}<p>No IOC leads in this supplied evidence. The gaps and scope still govern interpretation.</p>{{end}}
<h2>Investigation counts</h2><table><tr><th>Measure</th><th>Count / eligible population</th><th>Definition</th></tr>{{range $key,$value:=.TriageCounts}}<tr><td>{{$key}}</td><td>{{.Observed}} / {{.Expected}} | {{.Status}}</td><td>{{index $.TriageDefinitions $key}}</td></tr>{{end}}</table>
<h2>Coverage</h2><table><tr><th>Population</th><th>Observed</th><th>Expected</th><th>Scope</th></tr>
{{range $k,$v:=.Coverage}}<tr><td>{{$k}}</td><td>{{.Observed}}</td><td>{{if eq .Status "UNKNOWN"}}?{{else}}{{.Expected}}{{end}}</td><td>{{.Status}}</td></tr>{{end}}</table>
<details><summary>Job evidence and cancellation timing ({{len .Jobs}})</summary>{{range .Jobs}}<p>Run {{.Run}}.{{.Attempt}} · {{.Label}} ({{.Job}}) · {{.Outcome}} · {{.Progress}} · {{.Scope}} · {{.Uncertainty}}</p>{{end}}</details>
<h2 id="findings">Findings</h2>{{range .Findings}}<article><small>{{.ID}} · {{.Rule}} · run {{.Run}} / attempt {{.Attempt}} / job {{.Job}} / step {{.Step}}</small>
<h3>{{.Verdict}} · {{.Action}}</h3><code>{{.SHA}}</code><p>{{.Stage}} · {{.States}} · {{.Execution}} · {{.Match}} · window {{.Window}}</p>
<p>{{.Explanation}} {{.Limitation}}</p><p>Missing {{.Missing}} · counter-evidence {{.Counter}}</p><p>Stage outcome {{.StepStatus}} · job {{.JobStatus}} · {{.InvocationScope}}</p>{{range .Reasoning}}<p>{{.}}</p>{{end}}{{range .Alternatives}}<p>{{.}}</p>{{end}}<p>{{.Next}}</p>{{range .Evidence}}<a href="#{{.}}">{{.}}</a> {{end}}</article>{{else}}No attributed candidates in the available evidence.{{end}}
<h2>Potential exposure</h2>{{range .Exposure}}<details><summary>Run {{.Run}} · {{.Workflow}}</summary>
<p>Configured permissions {{.Config.Permissions}} · referenced secret names {{.Config.Secrets}} · effective permissions {{.Effective}} · impact {{.Impact}}</p>
{{range .Config.Jobs}}<p>{{.Key}} · {{.Permissions}} · environment {{.Environment}} · runner {{.Runner}} · deployment indicator {{.Deployment}} · artifact publication {{.Publication}}</p>{{end}}</details>{{end}}
<h2 id="gaps">Missing and conflicting evidence</h2>{{range .Gaps}}<p><b>{{.ID}} {{.Kind}}</b> · {{.Scope}} · {{.Locator}} · {{.Impact}} · {{.Recovery}}</p>{{else}}No recorded gaps within the declared scope.{{end}}
<h2 id="events">Timeline by source</h2>{{range .Evidence}}<article id="{{.ID}}"><small>{{.ID}} · {{.Time}} · {{.Locator}}</small><br>{{.Observation}}<br><code>{{.Digest}}</code></article>{{end}}
<h2>Scope by job</h2><p>{{.Decision}} · {{.Target}}</p>{{range .Jobs}}<p>Run {{.Run}}.{{.Attempt}} job {{.Job}} · {{.Label}} · {{.Progress}} · {{.Outcome}} · {{.Availability}} · {{.Scope}} {{.Uncertainty}}</p>{{end}}
<h2>Verification</h2><p>Run <code>runwitness verify DIR --strict --digest HEX</code> on the original bundle using a separately retained manifest digest. A self-consistent report alone establishes neither provenance nor completeness.</p></html>`))

func HTML(r analysis.Report) []byte {
	var b bytes.Buffer
	if e := page.Execute(&b, r); e != nil {
		panic(e)
	}
	return b.Bytes()
}
