# RunWitness investigation

    RunWitness  trungvt1108/runwitness-lab  ·  lab-probe  ·  github
    INCONCLUSIVE / INCOMPLETE   8 gaps   2 requests
    Incident decision ABSTAIN  ·  Target UNRESOLVED  ·  Job outcomes 0
    Inventory created ·  to  · 2/2 API requests · 0 reused runs
      gap  missing_inventory  runs
      gap  request_budget  /actions/runs/52907571385/workflow
      gap  request_budget  /actions/runs/52907640569/workflow
      gap  request_budget  runs
      gap  missing_workflow  runs/52907571385/workflow
    Use gaps for the complete list.
    

## Scope and limitations

    [
      "2026-12-31T05:51:45Z",
      "",
      "",
      "Runner-shaped lines are unauthenticated. Execution means observed handler entry. Effective permissions, secret access and impact remain unknown. Synthetic marker confined to this disposable repository. No threat claim."
    ]

## Inventory bounds

    {
      "filter": "created",
      "limit": 100,
      "budget": 2,
      "exhausted": true,
      "visible_only": true,
      "resume_hits": 0
    }

## Scope notes

    [
      "Completeness describes visible inventory and reported invocations only. Lifecycle hooks without metadata, indirect actions and missing runner output can remain invisible.",
      "Only records visible to this identity, max 100 runs. Attempt filter created. Inventory cannot prove absence of deleted records."
    ]

## Jobs and invocation evidence

    null

## Coverage

    {
      "attempts": {
        "observed": 0,
        "expected": 2,
        "status": "UNKNOWN"
      },
      "attribution": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "incident": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "inventory": {
        "observed": 2,
        "expected": 48,
        "status": "PARTIAL"
      },
      "job_evidence": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "jobs": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "logs": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "resolution": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "steps": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "terminal_jobs": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      }
    }

## Findings and next steps

    []

## Potential exposure

    [
      {
        "run": 52907571385,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "",
          "status": "missing_workflow"
        },
        "effective_permissions": "UNKNOWN",
        "impact": "UNKNOWN"
      },
      {
        "run": 52907640569,
        "workflow": ".github/workflows/lab.yml",
        "configured": {
          "digest": "",
          "status": "missing_workflow"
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
        "kind": "missing_inventory",
        "locator": "runs"
      },
      {
        "run": 0,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "request_budget",
        "locator": "/actions/runs/52907571385/workflow"
      },
      {
        "run": 0,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "request_budget",
        "locator": "/actions/runs/52907640569/workflow"
      },
      {
        "run": 0,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "request_budget",
        "locator": "runs"
      },
      {
        "run": 52907571385,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "missing_workflow",
        "locator": "runs/52907571385/workflow"
      },
      {
        "run": 52907571385,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "kind": "missing_attempt",
        "locator": "runs/52907571385/attempts/1"
      },
      {
        "run": 52907640569,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "missing_workflow",
        "locator": "runs/52907640569/workflow"
      },
      {
        "run": 52907640569,
        "attempt": 1,
        "job": 0,
        "step": 0,
        "kind": "missing_attempt",
        "locator": "runs/52907640569/attempts/1"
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
        "observation": ".github/workflows/lab.yml missing_workflow",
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
        "observation": ".github/workflows/lab.yml missing_workflow",
        "digest": ""
      }
    ]

## Verification

Run runwitness verify on the original bundle with --strict and an independently retained --digest.
