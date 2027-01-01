# Disposable GitHub Actions lab

**Hosted trial completed.** Four cycles covered 48 dispatches and eight reruns. [Measurements and unresolved observations](../docs/research/live-lab-results.md) use the frozen binary. Offline mode remains the default.

The lab measures the assumptions behind attribution. Both revisions are harmless. Revision A is the synthetic indicator. Revision B should never produce an exact A match. Keep the generated incident out of real investigations.

## Offline checks

From the RunWitness source tree, the following commands neither dispatch jobs nor require a GitHub token.

```sh
go test ./lab
go run ./lab
```

The second command prints a plan. One cycle contains twelve modes. The measured configuration used 48 dispatches and eight retries. The count flag bounds dispatches to 1–100. These are planned operations and can consume billable runner time.

| Mode | Observation to look for |
| --- | --- |
| success | A has pre, main and post steps. Compare the setup resolution with the timed group. |
| skip | Conditional main is skipped. Inspect any preparation and pre-stage observations separately. |
| failure | A returns a deliberate failure code after entering main. |
| cancel | Cancel only this dispatch when the wait step is in progress. Earlier stages may already have run. |
| partial | A succeeds in one job and B fails in another. Only failed jobs rerun. Look for A in attempt 1. |
| full | Both jobs run again. Compare job IDs across attempts. |
| matrix | Compare the two jobs by ID and label. |
| reuse | The caller references a local reusable workflow whose child uses A. Review any unresolved declaration. |
| composite | B uses a composite with two inert shell steps. |
| repeat | A, B, then a named A invocation share one job. Check which boundaries are unique. |

| interrupt | Cancel during a bounded wait in the main handler. |
| revision | Observe the second revision alone under the same repository and path. |

## Prepare an approved repository

Use a dedicated disposable repository you control on GitHub.com with default branch `main`, no user secrets, no other workflows and no concurrent writers. Confirm that Actions can use GitHub-hosted Ubuntu runners and that the account permits the planned minutes. The harness does not create repositories, push files or change settings.

1. Put this directory's [probe](probe/action.yml) and [composite](composite/action.yml) folders at that repository's root. Review and record the resulting full commit as A. The tiny Node 24 action prints fixed strings and reads only its own failure switch. Remote SHA references exercise pre stages because [GitHub's metadata reference](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax#runspre) excludes them for local actions.
2. Keep the inert actions identical except for replacing the literal `synthetic main A` with `synthetic main B` inside probe/main.js. Record the second commit as B.
3. Run the local preparation command below in the RunWitness tree. Replace `OWNER/NAME`, `COMMIT_A` and `COMMIT_B` throughout. Use a fresh output directory outside the source tree.

```sh
go run ./lab --repo OWNER/NAME --a COMMIT_A --b COMMIT_B --out ../lab-plan
```

4. Inspect and install the generated `.github/workflows/` directory in the disposable repository on `main`. Keep `synthetic.json` locally. Record the reviewed head as `COMMIT_C`. Ensure nobody can move `main` during the experiment. Checking the head before dispatch cannot eliminate a branch race.
5. Only after approval, supply a short-lived repository-scoped `GH_TOKEN` through your environment with Contents read and Actions write. Do not put it in commands or workflow inputs. The live command below can schedule, rerun and cancel workflows.

```sh
go run ./lab --repo OWNER/NAME --a COMMIT_A --b COMMIT_B --head COMMIT_C --count 48 --ledger ../dispatch.jsonl --execute OWNER/NAME
```

The harness checks remote file contents, verifies the current branch SHA before each request, dispatches serially and records the returned run ID. It stops on errors or unexpected results. Ctrl+C stops local polling and future dispatches. Check GitHub for a pending run before retrying. A request can succeed remotely before its result reaches the ledger. Preserve the existing ledger and inspect the actual run count first.

## Compare independent expectations

To verify the archived census with no credential or network, run `python benchmarks/phase2/live.py`. The independent [marker reader](observations/main.go) is restricted to the pinned disposable lab. Re-fetch only while the jobs are retained. It discards the raw bytes after matching the projected digest and counting inert marker lines. A changed digest or missing fetch is inconclusive. Its verdict counts pre and main separately. See [the live audit](../docs/research/live-lab-results.md) for the limits of the older structural inspector.

Remove the write credential and switch to a read-only collection credential. Use the same recorded commit IDs, the generated incident, and a fresh case directory. Run the CLI from your PATH.

```sh
runwitness collect --repo OWNER/NAME --incident ../lab-plan/synthetic.json --archive --output ../lab-case
runwitness verify ../lab-case --strict
go run ./lab --check ../lab-case --ledger ../dispatch.jsonl
```

Review collection status and gaps even when an alert produces a nonzero exit code. The last command reads the verified bundle offline, matches each ledger ID, checks attempt and active job counts, and flags unexpected revisions, missing archives, missing log observations and several attribution discrepancies. It prints counts per run. Compare ledger length to the planned dispatch count separately. Check named steps, exact event timestamps, step outcomes and differences between pre and main manually. Record any untestable assumptions, preserve the original results and keep all lab files separate from public benchmarks.

The harness targets the [dispatch](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event), [run and attempt](https://docs.github.com/en/rest/actions/workflow-runs) and [job](https://docs.github.com/en/rest/actions/workflow-jobs) REST contracts for API version `2026-03-10`. Documentation and [runner download](https://github.com/actions/runner/blob/main/src/Runner.Worker/ActionManager.cs#L1123-L1138) and [handler](https://github.com/actions/runner/blob/main/src/Runner.Worker/Handlers/Handler.cs#L95-L134) source checked on 2026-12-30. Actual GitHub responses and log formats remain unverified here.
