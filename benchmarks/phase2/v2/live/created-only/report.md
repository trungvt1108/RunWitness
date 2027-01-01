# RunWitness investigation

    RunWitness  trungvt1108/runwitness-lab  ·  lab-probe  ·  github
    INCONCLUSIVE / UNKNOWN   1 gaps   2 requests
    Incident decision ABSTAIN  ·  Target UNRESOLVED  ·  Job outcomes 0
    Inventory created · 2026-12-31T05:20:32Z to 2026-12-31T05:20:37Z · 2/1400 API requests · 0 reused runs
      gap  missing_inventory  runs
    

## Scope and limitations

    [
      "2026-12-31T05:50:02Z",
      "2026-12-31T05:20:32Z",
      "2026-12-31T05:20:37Z",
      "Runner-shaped lines are unauthenticated. Execution means observed handler entry. Effective permissions, secret access and impact remain unknown. Synthetic marker confined to this disposable repository. No threat claim."
    ]

## Inventory bounds

    {
      "filter": "created",
      "created_from": "2026-12-31T05:20:32Z",
      "limit": 100,
      "budget": 1400,
      "exhausted": false,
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
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "attribution": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "incident": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "inventory": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "job_evidence": {
        "observed": 0,
        "expected": 0,
        "status": "UNKNOWN"
      },
      "jobs": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "logs": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "resolution": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
      },
      "steps": {
        "observed": 0,
        "expected": 0,
        "status": "NOT_APPLICABLE"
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

    null

## Missing or conflicting evidence

    [
      {
        "run": 0,
        "attempt": 0,
        "job": 0,
        "step": 0,
        "kind": "missing_inventory",
        "locator": "runs"
      }
    ]

## Timeline by source

    []

## Verification

Run runwitness verify on the original bundle with --strict and an independently retained --digest.
