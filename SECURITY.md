# Security

Report vulnerabilities privately using the repository's GitHub private vulnerability reporting if enabled, otherwise request a private reporting channel from maintainers without posting exploit details or personal data. Do not test other users' installations.

Treat all catalog data and package bytes as untrusted. The marketplace must not grant its own worker authority. M1 only accepts bounded declarative theme JSON; no code, external assets or unrestricted Compose. Core validation remains mandatory at installation. The initial data-only catalog relies on curated GitHub publication, HTTPS, checksums and strict local validation; this is not independent publisher authentication. A compromised repository could replace both index and checksums.

No production signing keys or signing workflow are needed for the initial data-only catalog. Require human review and protected main, check exact artifact digests, preserve immutable version history, and document cache failure behavior and revocation policy. On a confirmed issue, delist/revoke through the curated catalog, block new installs/unsafe updates, preserve existing user data and provide a safe remediation path. Offline clients must distinguish stale advice from current checks. Executable community modules are excluded until a separate authenticated distribution and worker-boundary review.
