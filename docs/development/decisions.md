# Engineering decisions

* Retain normalized projections and SHA-256 commitments to source bytes. Discard log bodies, workflow text, API response bodies and signed URLs. Replay begins at the projection. Original source authenticity remains outside the boundary.
* Go standard library except for structured YAML parsing. Bounded JSON snapshots allow atomic publication of a case. Checkpoint interrupted collection separately.
* Model resolution during setup separately from successful preparation and observed action handler entry. Require a unique timed step, historical declaration and matching runner group. Nested or missing links create gaps. A tag never resolves through a present-day lookup.
* Preregister the synthetic test protocol and keep source inspection separate from tool measurements. No remote publishing or live lab without a designated scope.
