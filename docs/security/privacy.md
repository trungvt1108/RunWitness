# Privacy and retention

RunWitness performs offline analysis locally. Its collection mode reads one of GH_TOKEN and GITHUB_TOKEN and queries GitHub's repository APIs and permitted log storage. Environment variables can be visible to other processes running as the same account. Supply a short-lived read-only credential to a dedicated process and remove it from that process environment after use. Scan scope and token management are described in the [guide](../investigation-guide.md).

Workflow text and downloaded logs exist temporarily in memory. The projection records recognized timestamps, resolutions, SHA values, action names and line numbers. Configuration includes permission declarations, secret **names** and deployment or publication hints. These are possible exposures. The effective runner token, actual reads, data transfer and resulting harm remain unknown.

The label filter replaces selected token-like patterns, URLs, long and nonprintable labels. A short private string in an action ref, job, branch, environment or step label may survive. The filter does not guarantee anonymization. Avoid importing sensitive raw fixtures. Treat terminal capture, checkpoints, exports, crash reports and the entire bundle as confidential. Use private NTFS ACLs or a private Unix directory, approved encrypted storage and a documented retention schedule. Preserve original incident records in a separate restricted store if required. The product cannot retrieve deleted bytes.

Store cases outside the project and avoid linked or publicly synchronized directories. Keep hashes and original timestamps with the custody log. Minimize access and handle removal under the incident owner's preservation policy.
