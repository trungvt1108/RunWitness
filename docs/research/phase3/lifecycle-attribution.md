# Action stages and what they mean

The worker prepares actions while creating the job. It can prepare a use that a later condition skips. Runner metadata can define pre and post callbacks. Runner code registers cleanup separately and drains post steps after normal steps. Conditions, failures and cancellation still affect which steps run. A composite may include other handlers that a direct manifest cannot enumerate. See [ActionManager](https://github.com/actions/runner/blob/main/src/Runner.Worker/ActionManager.cs), [ActionRunner](https://github.com/actions/runner/blob/main/src/Runner.Worker/ActionRunner.cs), [StepsRunner](https://github.com/actions/runner/blob/main/src/Runner.Worker/StepsRunner.cs), [action metadata](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax) and [cancellation](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation). The source links explain runner semantics. They cannot authenticate a given projected log.

| Stage | Retained observation | Remaining question |
|---|---|---|
| Preparation | Direct use plus timed setup resolution or immutable revision | Whether files were newly fetched, and whether any code ran |
| Pre | Independent pre row and a stage-specific timed boundary | Its presence cannot license main |
| Main | Matching declaration, runner boundary, service row, version and stage | Entry evidence cannot demonstrate a specific effect |
| Post | Listed cleanup row, independent result, registration status and unknown entry when no corroboration | A terminal cleanup result alone cannot show the handler ran |
| Cancellation | Result attached to the observed ordinal | A later cancellation cannot undo an earlier witnessed entry |

The [24 positive misses](../../../benchmarks/phase3/v3/audit/cleanup-24.csv) have an affected main in all 24 cases. The direct entry now survives a subsequent unresolved cleanup. The remaining 24 of the same family had a main outside the affected set and lack sufficient cleanup evidence for the lifecycle exclusion. All 48 cleanup-only mandatory cases still withhold. In the hosted investigation 76 post rows remain without independent entry proof. A trusted step trace, pinned action metadata for the expected callback, and a separately bound handler-start receipt would help distinguish registration, launch and completion. Code effects need another witness. A synthetic outcome or marker used by an evaluator never enters the observation rule. [CLI lifecycle results](../../../benchmarks/phase3/v3/audit/legacy-families.csv)

The step model used in the sealed exercise assumes completed success and failure service rows denote dispatch of the bound main step. It has no estimate of post execution. For example, the 24 old positive cleanup rows are recovered by the handler rule while the conditional step model withholds on those 24. The models answer different questions.
