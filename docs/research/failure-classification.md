# Discrepancies and abstentions

The [crosswalk](../../benchmarks/phase2/v2/crosswalk.csv) is the union of 311 historical completeness errors and 503 historical abstentions. Their intersection contains 175 cases. Each row includes a stable case ID, original split, latent truth, visibility, cancellation location when applicable, scope, decisions, old/new gaps and rationale. [The audit](../../benchmarks/phase2/audit.py) re-reads the frozen generator projection and both compressed CLI ledgers. A locator gives run, attempt, job and terminal step. The target set derives from prior findings.

| Cancellation location set | Cases |
| --- | ---: |
| During the target only | 43 |
| Later step only | 140 |
| Another job only | 35 |
| Other job and during target | 20 |
| Other job and later step | 55 |
| During and later | 18 |

All 311 were implementation defects under the original closed fixture protocol. Every implicated job had a terminal interrupted step, retained logs and step metadata. There were 136 positive decisions with a scope discrepancy and 175 unnecessary negative abstentions. Both cohorts now reach complete scope within the supplied inventory. No label changed. The other four requested discrepancy explanations have zero primary assignments in this ledger. A separate ground-truth limitation is that the generator represents scheduled handler entry. It cannot certify absence of invisible cleanup in hosted records.

| Route | v1 abstentions | Disposition in v2 |
| --- | ---: | --- |
| A · existing evidence | 175 | 175 negatives supported by the frozen truth |
| B · possible read-only recovery | 99 | 25 missing attempts plus 74 denied logs. Recovery depends on retention and scope |
| C · independent telemetry | 74 | Expired logs. No independent archive supplied |
| D · unobservable from these records | 55 | Missing records without a demonstrated recovery path |
| E · manual conflict review | 100 | Contradictions preserved. No automatic arbitration |

All 192 abstained positives remained open. The 311 abstained negatives became 136. The observed existing-evidence recovery is 175/175 for class A and 175/503 for the entire abstention population. Recovery for B and C is unmeasured. The remaining 328/900 are unresolved with the currently projected evidence. Calling them irrecoverable forever would exceed the available data. For conflicting records the engine identified 100/100 conflicts. It resolved zero automatically, so correctness among automated resolutions has a zero denominator.
