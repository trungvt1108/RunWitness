# Investigate a repository

## Define the question

Write down the repository, incident ID and investigation period. Review the [pack's source evidence](research/incident-analysis.md), especially approximate windows and gaps in published indicators. Review prior runs that could have been rerun during the incident. A narrow run creation filter can exclude them.

Start from a trusted binary, a private working directory and a repository you are authorized to inspect. For GitHub.com, supply a short-lived, repository-scoped credential through `GH_TOKEN` or `GITHUB_TOKEN` with Actions read, Contents read and normal repository metadata access. The product never requires write access. Do not paste credentials into commands, logs or tickets. GitHub's REST references for [runs](https://docs.github.com/en/rest/actions/workflow-runs), [jobs](https://docs.github.com/en/rest/actions/workflow-jobs) and [workflow contents](https://docs.github.com/en/rest/repos/contents#get-repository-content) describe these permissions and the available response fields. Checked on 2026-12-30.

## Collect and preserve

Substitute the authorized repository for `OWNER/REPO`. The date range illustrates a widened search around the changed-files incident. Expand it further if earlier runs may have been retried.

```sh
runwitness doctor
runwitness incidents list
runwitness collect --repo OWNER/REPO --incident tj-actions-2025 --since 2025-02-01T00:00:00Z --until 2025-03-17T23:59:59Z --max-runs 500 --output case-01
```

Save the manifest digest from stderr independently. Check the process status before continuing. Codes 1–3 represent completed analyses requiring attention. If collection fails, check for a published partial case or a checkpoint, preserve the errors and follow [troubleshooting](troubleshooting.md). Preserve raw originals separately if policy requires them. The bundle contains projections and hashes.

Collection also writes a sibling directory such as `case-01.checkpoint` with resume data. Restrict access to it alongside the original case and apply your evidence retention policy. Share the verified bundle separately.

## Decide what the case supports

```sh
runwitness verify case-01 --strict
runwitness coverage case-01
runwitness gaps case-01
runwitness report case-01
```

1. Compare inventory and attempts with any independent register. Record unavailable periods and API truncation. A blank report has little value without its denominator.
2. Open the local HTML report or use `runwitness explain FINDING_ID --bundle case-01`. Substitute the displayed ID. Check the exact repository and SHA, attempt, job, lifecycle stage, timestamps, evidence IDs and counter-evidence.
3. For an execution finding, inspect declared workflow and job permissions, referenced secret names, environment and runner information. Cross-check with independent identity, deployment and artifact audit records. Follow your organization's incident response procedures. Report observed access separately from potential exposure.
4. Preserve unresolved candidates with their gap reasons. Seek retained independent records for missing evidence. Avoid reconstructing the historical SHA from a current tag or treating a new run as proof of an old one.

## Compare a second definition or share a report

```sh
runwitness analyze case-01 --incident reviewdog-2025 --output case-02
runwitness compare case-01 case-02 --json
runwitness export case-01 --format markdown --output case-notes.md
```

Comparing definitions on the same observations changes the question. A lower finding count does not establish remediation. Keep the initial bundle, digest, binary version, collection range and incident definition together in the case record. Share only through approved channels. The recipient should use the original tool version and a trusted digest as shown in the [quickstart](quickstart.md).

For a network-free rehearsal, substitute a [demo case](quickstart.md) and compare it with a reanalysis using `synthetic`.
