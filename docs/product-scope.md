# RunWitness product scope

RunWitness supports GitHub Actions supply-chain incident triage, historical evidence reconstruction and offline evidence verification. It turns retained source observations into an investigation queue with traceable identities, explicit gaps and bounded exclusions.

The first release supports repository-scoped collection, available run and attempt inventories, individual job log retrieval, historically bound workflow declarations, source-reported action resolution, lifecycle observations, partial rerun analysis, investigation leads and deterministic bundle verification. Local reusable workflow edges require historical caller and callee revisions and corroborating metadata. Unsupported external or nested dependencies remain visible.

| Concept | Meaning |
|---|---|
| Source observation | A retained workflow, service row, setup resolution or parsed log record |
| Reported execution | Correlated source records report handler activity, with unresolved upstream authenticity |
| Potential exposure | A relevant declaration, version or observation requires investigation |
| Authenticated execution | An independently authenticated entry assertion, currently NOT DEMONSTRATED |
| Scoped exclusion | The supplied direct inventory excludes the selected component under its stated closure assumptions |
| Completeness | Which requested inventories, histories, logs and attribution links remain open |

A partial rerun can succeed while omitting the job that used the affected revision in an earlier attempt. A prepared action can have a skipped main step. Independent pre/post outcomes cannot be inferred from main. The report keeps earlier attempts, observed identities, counterevidence and missing data available together.

Lead categories express review actions rather than probability. Each lead retains its repository, workflow, run, attempt, job, component, historical SHA when available, stage/step binding, IOC match, source and evidence links, uncertainty, counterevidence and recommended action. A lead can remain useful when the forensic execution verdict withholds.

The tool runs locally without an AI API or backend. Collection uses the operator's repository read credential. Other commands use local bundles. A recipient can verify a bundle against a separately retained digest using the matching binary. This checks integrity and reproducibility within the retained projection. It cannot certify the upstream writer or recover deleted telemetry. Research towards additional authenticated runtime evidence remains separate from release claims.
