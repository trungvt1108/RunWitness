# RunWitness investigation

    RunWitness  trungvt1108/runwitness-lab  ·  lab-probe  ·  github
    KNOWN_BAD_EXECUTION / PARTIAL   4 gaps   17 requests
    Incident decision POSITIVE  ·  Target POSITIVE_WITH_GAPS  ·  Job outcomes 6
    Inventory attempt_started · 2026-12-31T05:20:32Z to 2026-12-31T05:20:37Z · 17/1400 API requests · 0 reused runs
    F-a909caa0c346dc99  run 52907736214.2  job 163797712797  step 2  trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651  NO_MATCH_OBSERVED
      OBSERVED · stage pre · step success · Preserve remaining logs and review workflow permissions and independent audit records.
    F-dd3840dbb8664a37  run 52907736214.2  job 163797712797  step 3  trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651  NO_MATCH_OBSERVED
      OBSERVED · stage main · step success · Preserve remaining logs and review workflow permissions and independent audit records.
    F-8de5277e88ee49f1  run 52907736214.2  job 163797712797  step 6  trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651  INCONCLUSIVE
      NOT_OBSERVED · stage post · step success · Obtain the exact attempt&#39;s step metadata and untruncated job log before attributing execution.
    F-09073035a132464a  run 52907736214.2  job 163797714583  step 2  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  KNOWN_BAD_EXECUTION
      OBSERVED · stage pre · step success · Preserve remaining logs and review workflow permissions and independent audit records.
    F-40c19f076a053edd  run 52907736214.2  job 163797714583  step 4  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  KNOWN_BAD_EXECUTION
      OBSERVED · stage main · step success · Preserve remaining logs and review workflow permissions and independent audit records.
    F-144ccca6ae9ffc6a  run 52907736214.2  job 163797714583  step 10  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  KNOWN_BAD_DOWNLOAD
      NOT_OBSERVED · stage post · step success · Obtain the exact attempt&#39;s step metadata and untruncated job log before attributing execution.
    F-568124f536ca3d6d  run 52907736214.2  job 163797715144  step 0  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  SKIPPED_ACTION
      SKIPPED · stage unknown · step  · Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit.
    F-01686183feada853  run 52907736214.2  job 163797715146  step 0  trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651  SKIPPED_ACTION
      SKIPPED · stage unknown · step  · Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit.
    F-035ef090727b2f4b  run 52907736214.2  job 163797715146  step 0  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  SKIPPED_ACTION
      SKIPPED · stage unknown · step  · Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit.
    F-9400e570f083117c  run 52907736214.2  job 163797715189  step 0  trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651  SKIPPED_ACTION
      SKIPPED · stage unknown · step  · Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit.
    F-131031c7534f22ca  run 52907736214.2  job 163797768027  step 0  trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d  SKIPPED_ACTION
      SKIPPED · stage unknown · step  · Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit.
      gap  invalid_or_partial_archive  /actions/runs/52907736214/attempts/2
      gap  ambiguous_attribution  runs/52907736214/attempts/2/jobs/163797712797
      gap  ambiguous_attribution  runs/52907736214/attempts/2/jobs/163797714583
      gap  unsupported_component  runs/52907736214/attempts/2/jobs/163797715189
    

## Scope and limitations

    [
      "2026-12-31T05:35:25Z",
      "2026-12-31T05:20:32Z",
      "2026-12-31T05:20:37Z",
      "Runner-shaped lines are unauthenticated. Execution means observed handler entry. Effective permissions, secret access and impact remain unknown. Synthetic marker confined to this disposable repository. No threat claim."
    ]

## Inventory bounds

    {
      "filter": "attempt_started",
      "limit": 100,
      "budget": 1400,
      "exhausted": false,
      "visible_only": true,
      "resume_hits": 0
    }

## Scope notes

    [
      "Completeness describes visible inventory and reported invocations only. Lifecycle hooks without metadata, indirect actions and missing runner output can remain invisible.",
      "Only records visible to this identity, max 100 runs. Attempt filter attempt_started. Inventory cannot prove absence of deleted records."
    ]

## Jobs and invocation evidence

    [
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 0,
        "name": "retry",
        "conclusion": "success",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "ok",
        "step_evidence": "ORDERED",
        "target_attribution": "UNRESOLVED",
        "scope": "PARTIAL",
        "uncertainty": [
          "ambiguous_attribution"
        ]
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 0,
        "name": "probe",
        "conclusion": "success",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "ok",
        "step_evidence": "ORDERED",
        "target_attribution": "UNRESOLVED",
        "scope": "PARTIAL",
        "uncertainty": [
          "ambiguous_attribution"
        ]
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715144,
        "step": 0,
        "name": "matrix",
        "conclusion": "skipped",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "unknown",
        "step_evidence": "INDETERMINATE",
        "target_attribution": "ACCOUNTED",
        "scope": "ACCOUNTED",
        "uncertainty": null
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715146,
        "step": 0,
        "name": "repeat",
        "conclusion": "skipped",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "unknown",
        "step_evidence": "INDETERMINATE",
        "target_attribution": "ACCOUNTED",
        "scope": "ACCOUNTED",
        "uncertainty": null
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715189,
        "step": 0,
        "name": "composite",
        "conclusion": "skipped",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "unknown",
        "step_evidence": "INDETERMINATE",
        "target_attribution": "ACCOUNTED",
        "scope": "PARTIAL",
        "uncertainty": [
          "unsupported_component"
        ]
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797768027,
        "step": 0,
        "name": "interrupt",
        "conclusion": "skipped",
        "progress": "TERMINAL",
        "cause": "UNKNOWN",
        "relevance": "DIRECT_OR_POTENTIAL",
        "log_availability": "unknown",
        "step_evidence": "INDETERMINATE",
        "target_attribution": "ACCOUNTED",
        "scope": "ACCOUNTED",
        "uncertainty": null
      }
    ]

## Coverage

    {
      "attempts": {
        "observed": 6,
        "expected": 6,
        "status": "ACCOUNTED"
      },
      "attribution": {
        "observed": 9,
        "expected": 11,
        "status": "PARTIAL"
      },
      "excluded_attempts": {
        "observed": 5,
        "expected": 5,
        "status": "ACCOUNTED"
      },
      "incident": {
        "observed": 6,
        "expected": 11,
        "status": "PARTIAL"
      },
      "inventory": {
        "observed": 5,
        "expected": 5,
        "status": "ACCOUNTED"
      },
      "job_evidence": {
        "observed": 3,
        "expected": 6,
        "status": "PARTIAL"
      },
      "jobs": {
        "observed": 6,
        "expected": 6,
        "status": "ACCOUNTED"
      },
      "logs": {
        "observed": 2,
        "expected": 2,
        "status": "ACCOUNTED"
      },
      "resolution": {
        "observed": 6,
        "expected": 11,
        "status": "PARTIAL"
      },
      "steps": {
        "observed": 12,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "terminal_jobs": {
        "observed": 6,
        "expected": 6,
        "status": "ACCOUNTED"
      }
    }

## Findings and next steps

    [
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files.",
          "One timed group agrees with the declared action, label and step outcome."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry.",
          "A skipped step is inconsistent with this observed boundary."
        ],
        "invocation_completeness": "SUPPORTED",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 2,
        "id": "F-a909caa0c346dc99",
        "rule": "RW06",
        "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "stage": "pre",
        "sha": "531aa0bad7cf4da04b74e687be54c34087d31651",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "ORDER_CORROBORATED",
          "STARTED",
          "EXECUTION_OBSERVED",
          "COMPLETED"
        ],
        "execution": "OBSERVED",
        "match": "NO_KNOWN_MATCH",
        "window": "UNKNOWN",
        "verdict": "NO_MATCH_OBSERVED",
        "explanation": "The resolved revision is outside the selected list.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-0f54996d88c69f5d82c4",
          "E-8b7df601def6838f9be3",
          "E-f921b1a6d48898cae270",
          "E-259714d5074443301bea"
        ],
        "missing": null,
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access. A pre-stage observation alone cannot establish main-stage entry.",
        "next": "Preserve remaining logs and review workflow permissions and independent audit records."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files.",
          "One timed group agrees with the declared action, label and step outcome."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry.",
          "A skipped step is inconsistent with this observed boundary."
        ],
        "invocation_completeness": "SUPPORTED",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 3,
        "id": "F-dd3840dbb8664a37",
        "rule": "RW06",
        "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "stage": "main",
        "sha": "531aa0bad7cf4da04b74e687be54c34087d31651",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "ORDER_CORROBORATED",
          "STARTED",
          "EXECUTION_OBSERVED",
          "COMPLETED"
        ],
        "execution": "OBSERVED",
        "match": "NO_KNOWN_MATCH",
        "window": "UNKNOWN",
        "verdict": "NO_MATCH_OBSERVED",
        "explanation": "The resolved revision is outside the selected list.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-0f54996d88c69f5d82c4",
          "E-8b7df601def6838f9be3",
          "E-4cf4126ece071701c7fb",
          "E-e887acb6dad0cc47f152"
        ],
        "missing": null,
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Preserve remaining logs and review workflow permissions and independent audit records."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "OPEN",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 6,
        "id": "F-8de5277e88ee49f1",
        "rule": "RW07",
        "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "stage": "post",
        "sha": "531aa0bad7cf4da04b74e687be54c34087d31651",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "UNKNOWN"
        ],
        "execution": "NOT_OBSERVED",
        "match": "NO_KNOWN_MATCH",
        "window": "UNKNOWN",
        "verdict": "INCONCLUSIVE",
        "explanation": "Insufficient evidence to decide.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-0f54996d88c69f5d82c4",
          "E-8b7df601def6838f9be3",
          "E-0c90d826eefdf0e64481"
        ],
        "missing": [
          "unique execution boundary"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Obtain the exact attempt's step metadata and untruncated job log before attributing execution."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files.",
          "One timed group agrees with the declared action, label and step outcome."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry.",
          "A skipped step is inconsistent with this observed boundary."
        ],
        "invocation_completeness": "SUPPORTED",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 2,
        "id": "F-09073035a132464a",
        "rule": "RW03",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "pre",
        "sha": "e8278af14e1e200cff784caff1dca7ca69a9520d",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "ORDER_CORROBORATED",
          "STARTED",
          "EXECUTION_OBSERVED",
          "COMPLETED"
        ],
        "execution": "OBSERVED",
        "match": "EXACT_KNOWN_BAD_MATCH",
        "window": "UNKNOWN",
        "verdict": "KNOWN_BAD_EXECUTION",
        "explanation": "Setup and a unique timed handler group agree with the step and historical declaration.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-10b5299b4b5083c7e255",
          "E-305979605f2e79017982",
          "E-518312c111def2ea6e07",
          "E-a2ad543ed20ca6d5fe8b"
        ],
        "missing": null,
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access. A pre-stage observation alone cannot establish main-stage entry.",
        "next": "Preserve remaining logs and review workflow permissions and independent audit records."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files.",
          "One timed group agrees with the declared action, label and step outcome."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry.",
          "A skipped step is inconsistent with this observed boundary."
        ],
        "invocation_completeness": "SUPPORTED",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 4,
        "id": "F-40c19f076a053edd",
        "rule": "RW03",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "main",
        "sha": "e8278af14e1e200cff784caff1dca7ca69a9520d",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "ORDER_CORROBORATED",
          "STARTED",
          "EXECUTION_OBSERVED",
          "COMPLETED"
        ],
        "execution": "OBSERVED",
        "match": "EXACT_KNOWN_BAD_MATCH",
        "window": "UNKNOWN",
        "verdict": "KNOWN_BAD_EXECUTION",
        "explanation": "Setup and a unique timed handler group agree with the step and historical declaration.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-10b5299b4b5083c7e255",
          "E-305979605f2e79017982",
          "E-bc14593807f31aa23647",
          "E-462d7aa624b89e70b623"
        ],
        "missing": null,
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Preserve remaining logs and review workflow permissions and independent audit records."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "Timed setup metadata binds the historical SHA to this attempt and job.",
          "Successful setup supports preparation. A cache may have supplied the files."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "OPEN",
        "step_status": "success",
        "job_status": "success",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 10,
        "id": "F-144ccca6ae9ffc6a",
        "rule": "RW04",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "post",
        "sha": "e8278af14e1e200cff784caff1dca7ca69a9520d",
        "states": [
          "DECLARED",
          "RESOLVED",
          "DOWNLOADED",
          "UNKNOWN"
        ],
        "execution": "NOT_OBSERVED",
        "match": "EXACT_KNOWN_BAD_MATCH",
        "window": "UNKNOWN",
        "verdict": "KNOWN_BAD_DOWNLOAD",
        "explanation": "Setup prepared the matching revision. Execution is unresolved.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-10b5299b4b5083c7e255",
          "E-305979605f2e79017982",
          "E-ffb80247d11df194ab1e"
        ],
        "missing": [
          "unique execution boundary"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Obtain the exact attempt's step metadata and untruncated job log before attributing execution."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "The API explicitly reports skip. Review the other lifecycle stages independently."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "SKIPPED",
        "step_status": "",
        "job_status": "skipped",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715144,
        "step": 0,
        "id": "F-568124f536ca3d6d",
        "rule": "RW02",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "unknown",
        "sha": "",
        "states": [
          "DECLARED",
          "SKIPPED"
        ],
        "execution": "SKIPPED",
        "match": "POTENTIAL_MATCH",
        "window": "UNKNOWN",
        "verdict": "SKIPPED_ACTION",
        "explanation": "The job or this lifecycle step was skipped.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-cd3c61ea4873732cd174"
        ],
        "missing": [
          "complete job log"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "The API explicitly reports skip. Review the other lifecycle stages independently."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "SKIPPED",
        "step_status": "",
        "job_status": "skipped",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715146,
        "step": 0,
        "id": "F-01686183feada853",
        "rule": "RW02",
        "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "stage": "unknown",
        "sha": "",
        "states": [
          "DECLARED",
          "SKIPPED"
        ],
        "execution": "SKIPPED",
        "match": "UNKNOWN",
        "window": "UNKNOWN",
        "verdict": "SKIPPED_ACTION",
        "explanation": "The job or this lifecycle step was skipped.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-3d574bbcdeba01396874"
        ],
        "missing": [
          "complete job log"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "The API explicitly reports skip. Review the other lifecycle stages independently."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "SKIPPED",
        "step_status": "",
        "job_status": "skipped",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715146,
        "step": 0,
        "id": "F-035ef090727b2f4b",
        "rule": "RW02",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "unknown",
        "sha": "",
        "states": [
          "DECLARED",
          "SKIPPED"
        ],
        "execution": "SKIPPED",
        "match": "POTENTIAL_MATCH",
        "window": "UNKNOWN",
        "verdict": "SKIPPED_ACTION",
        "explanation": "The job or this lifecycle step was skipped.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-3d574bbcdeba01396874"
        ],
        "missing": [
          "complete job log"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "The API explicitly reports skip. Review the other lifecycle stages independently."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "SKIPPED",
        "step_status": "",
        "job_status": "skipped",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715189,
        "step": 0,
        "id": "F-9400e570f083117c",
        "rule": "RW02",
        "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651",
        "stage": "unknown",
        "sha": "",
        "states": [
          "DECLARED",
          "SKIPPED"
        ],
        "execution": "SKIPPED",
        "match": "UNKNOWN",
        "window": "UNKNOWN",
        "verdict": "SKIPPED_ACTION",
        "explanation": "The job or this lifecycle step was skipped.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-c21a7e21c9778c4abf5a"
        ],
        "missing": [
          "complete job log"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
      },
      {
        "reasoning": [
          "Historical workflow binds the component and reference to this job.",
          "The API explicitly reports skip. Review the other lifecycle stages independently."
        ],
        "alternatives": [
          "A tag today cannot resolve a historical invocation.",
          "Setup alone cannot prove handler entry."
        ],
        "invocation_completeness": "SKIPPED",
        "step_status": "",
        "job_status": "skipped",
        "run": 52907736214,
        "attempt": 2,
        "job": 163797768027,
        "step": 0,
        "id": "F-131031c7534f22ca",
        "rule": "RW02",
        "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "stage": "unknown",
        "sha": "",
        "states": [
          "DECLARED",
          "SKIPPED"
        ],
        "execution": "SKIPPED",
        "match": "POTENTIAL_MATCH",
        "window": "UNKNOWN",
        "verdict": "SKIPPED_ACTION",
        "explanation": "The job or this lifecycle step was skipped.",
        "evidence": [
          "E-561f2aadc9ea55115f6e",
          "E-5e549c849dfa659c4898"
        ],
        "missing": [
          "complete job log"
        ],
        "counter_evidence": null,
        "limitation": "Handler entry cannot establish payload success or data access.",
        "next": "Check retention, read scope and authorized archives for this job. Keep unavailable evidence explicit."
      }
    ]

## Potential exposure

    [
      {
        "run": 52907571385,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d",
          "status": "ok",
          "permissions": [
            "none"
          ],
          "jobs": [
            {
              "key": "composite",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "interrupt",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Cancel during main"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "matrix",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "probe",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "repeat",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Named repeat"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "retry",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            }
          ]
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      },
      {
        "run": 52907605222,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d",
          "status": "ok",
          "permissions": [
            "none"
          ],
          "jobs": [
            {
              "key": "composite",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "interrupt",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Cancel during main"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "matrix",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "probe",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "repeat",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Named repeat"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "retry",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            }
          ]
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      },
      {
        "run": 52907640569,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d",
          "status": "ok",
          "permissions": [
            "none"
          ],
          "jobs": [
            {
              "key": "composite",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "interrupt",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Cancel during main"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "matrix",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "probe",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "repeat",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Named repeat"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "retry",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            }
          ]
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      },
      {
        "run": 52907675530,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d",
          "status": "ok",
          "permissions": [
            "none"
          ],
          "jobs": [
            {
              "key": "composite",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "interrupt",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Cancel during main"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "matrix",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "probe",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "repeat",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Named repeat"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "retry",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            }
          ]
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      },
      {
        "run": 52907736214,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d",
          "status": "ok",
          "permissions": [
            "none"
          ],
          "jobs": [
            {
              "key": "composite",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/composite@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "interrupt",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Cancel during main"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "matrix",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "probe",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "repeat",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                },
                {
                  "action": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
                  "name": "Named repeat"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            },
            {
              "key": "retry",
              "name": "",
              "uses": [
                {
                  "action": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651"
                }
              ],
              "runner": "ubuntu-latest",
              "deployment": false,
              "publication": false
            }
          ]
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      }
    ]

## Missing or conflicting evidence

    [
      {
        "run": 0,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "invalid_or_partial_archive",
        "locator": "/actions/runs/52907736214/attempts/2"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 6,
        "kind": "ambiguous_attribution",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 10,
        "kind": "ambiguous_attribution",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715189,
        "step": 0,
        "kind": "unsupported_component",
        "locator": "runs/52907736214/attempts/2/jobs/163797715189"
      }
    ]

## Timeline by source

    [
      {
        "run": 52907571385,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "id": "E-cf315927a3c52c601eea",
        "type": "workflow",
        "locator": "runs/52907571385/workflow",
        "time": "2026-12-31T05:18:42Z",
        "observation": ".github/workflows/lab.yml ok",
        "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d"
      },
      {
        "run": 52907571385,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "id": "E-8041dd929894304e69b8",
        "type": "attempt",
        "locator": "runs/52907571385/attempts/1",
        "time": "2026-12-31T05:18:42Z",
        "observation": "BEFORE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907605222,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "id": "E-0548d2ce3168edaf7898",
        "type": "workflow",
        "locator": "runs/52907605222/workflow",
        "time": "2026-12-31T05:18:59Z",
        "observation": ".github/workflows/lab.yml ok",
        "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d"
      },
      {
        "run": 52907605222,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "id": "E-563eb3d89ad30dc1a2e0",
        "type": "attempt",
        "locator": "runs/52907605222/attempts/1",
        "time": "2026-12-31T05:18:59Z",
        "observation": "BEFORE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907640569,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "id": "E-b2a56f31699d14fdf03f",
        "type": "workflow",
        "locator": "runs/52907640569/workflow",
        "time": "2026-12-31T05:19:17Z",
        "observation": ".github/workflows/lab.yml ok",
        "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d"
      },
      {
        "run": 52907640569,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "id": "E-7f32714b856f5a14ac87",
        "type": "attempt",
        "locator": "runs/52907640569/attempts/1",
        "time": "2026-12-31T05:19:17Z",
        "observation": "BEFORE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907675530,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "id": "E-725d26afeb06c5c7483e",
        "type": "workflow",
        "locator": "runs/52907675530/workflow",
        "time": "2026-12-31T05:19:35Z",
        "observation": ".github/workflows/lab.yml ok",
        "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d"
      },
      {
        "run": 52907675530,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "id": "E-bfb06f3fb2764cd375ad",
        "type": "attempt",
        "locator": "runs/52907675530/attempts/1",
        "time": "2026-12-31T05:19:35Z",
        "observation": "BEFORE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "id": "E-561f2aadc9ea55115f6e",
        "type": "workflow",
        "locator": "runs/52907736214/workflow",
        "time": "2026-12-31T05:20:05Z",
        "observation": ".github/workflows/lab.yml ok",
        "digest": "1d8cdd2626600fcb85ef547a7660d8a28c6ac221cfe023de3d7b2f1a5484888d"
      },
      {
        "run": 52907736214,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "id": "E-ddbc598e330d0b3125a7",
        "type": "attempt",
        "locator": "runs/52907736214/attempts/1",
        "time": "2026-12-31T05:20:05Z",
        "observation": "BEFORE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 0,
        "step": 0,
        "id": "E-e4ffae2c294cfa033090",
        "type": "attempt",
        "locator": "runs/52907736214/attempts/2",
        "time": "2026-12-31T05:20:33Z",
        "observation": "IN_SCOPE d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 0,
        "id": "E-0f54996d88c69f5d82c4",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797",
        "time": "2026-12-31T05:20:43Z",
        "observation": "retry success log=ok",
        "digest": "cfafa9194983922f2be2ed1f0705c0743f42d47c404aaf5e34bafcda28b26591"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 1,
        "id": "E-8b7df601def6838f9be3",
        "type": "resolve",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/logs/L30/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44.3634281Z",
        "observation": "trungvt1108/runwitness-lab@531aa0bad7cf4da04b74e687be54c34087d31651 531aa0bad7cf4da04b74e687be54c34087d31651",
        "digest": "cfafa9194983922f2be2ed1f0705c0743f42d47c404aaf5e34bafcda28b26591"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 2,
        "id": "E-f921b1a6d48898cae270",
        "type": "group",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/logs/L32/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44.6876257Z",
        "observation": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651 ",
        "digest": "cfafa9194983922f2be2ed1f0705c0743f42d47c404aaf5e34bafcda28b26591"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 3,
        "id": "E-4cf4126ece071701c7fb",
        "type": "group",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/logs/L38/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44.7382895Z",
        "observation": "trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651 ",
        "digest": "cfafa9194983922f2be2ed1f0705c0743f42d47c404aaf5e34bafcda28b26591"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 2,
        "id": "E-259714d5074443301bea",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/steps/2/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44Z",
        "observation": "Pre Run trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651 success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 3,
        "id": "E-e887acb6dad0cc47f152",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/steps/3/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44Z",
        "observation": "Run trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651 success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797712797,
        "step": 6,
        "id": "E-0c90d826eefdf0e64481",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797712797/steps/6/trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651",
        "time": "2026-12-31T05:20:44Z",
        "observation": "Post Run trungvt1108/runwitness-lab/probe@531aa0bad7cf4da04b74e687be54c34087d31651 success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 0,
        "id": "E-10b5299b4b5083c7e255",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583",
        "time": "2026-12-31T05:20:15Z",
        "observation": "probe success log=ok",
        "digest": "0d678b07a81e2a34a964bec185da316777dcc26bfad5fe3b68674ba6a066a3d8"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 1,
        "id": "E-305979605f2e79017982",
        "type": "resolve",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/logs/L30/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16.2862677Z",
        "observation": "trungvt1108/runwitness-lab@e8278af14e1e200cff784caff1dca7ca69a9520d e8278af14e1e200cff784caff1dca7ca69a9520d",
        "digest": "0d678b07a81e2a34a964bec185da316777dcc26bfad5fe3b68674ba6a066a3d8"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 2,
        "id": "E-518312c111def2ea6e07",
        "type": "group",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/logs/L32/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16.6623521Z",
        "observation": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d ",
        "digest": "0d678b07a81e2a34a964bec185da316777dcc26bfad5fe3b68674ba6a066a3d8"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 4,
        "id": "E-bc14593807f31aa23647",
        "type": "group",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/logs/L43/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16.7373708Z",
        "observation": "trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d ",
        "digest": "0d678b07a81e2a34a964bec185da316777dcc26bfad5fe3b68674ba6a066a3d8"
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 2,
        "id": "E-a2ad543ed20ca6d5fe8b",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/steps/2/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16Z",
        "observation": "Pre Run trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 4,
        "id": "E-462d7aa624b89e70b623",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/steps/4/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16Z",
        "observation": "Run trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797714583,
        "step": 10,
        "id": "E-ffb80247d11df194ab1e",
        "type": "step",
        "locator": "runs/52907736214/attempts/2/jobs/163797714583/steps/10/trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d",
        "time": "2026-12-31T05:20:16Z",
        "observation": "Post Run trungvt1108/runwitness-lab/probe@e8278af14e1e200cff784caff1dca7ca69a9520d success",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715144,
        "step": 0,
        "id": "E-cd3c61ea4873732cd174",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797715144",
        "time": "2026-12-31T05:20:36Z",
        "observation": "matrix skipped log=unknown",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715146,
        "step": 0,
        "id": "E-3d574bbcdeba01396874",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797715146",
        "time": "2026-12-31T05:20:36Z",
        "observation": "repeat skipped log=unknown",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797715189,
        "step": 0,
        "id": "E-c21a7e21c9778c4abf5a",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797715189",
        "time": "2026-12-31T05:20:36Z",
        "observation": "composite skipped log=unknown",
        "digest": ""
      },
      {
        "run": 52907736214,
        "attempt": 2,
        "job": 163797768027,
        "step": 0,
        "id": "E-5e549c849dfa659c4898",
        "type": "job",
        "locator": "runs/52907736214/attempts/2/jobs/163797768027",
        "time": "2026-12-31T05:20:44Z",
        "observation": "interrupt skipped log=unknown",
        "digest": ""
      }
    ]

## Verification

Run runwitness verify on the original bundle with --strict and an independently retained --digest.
