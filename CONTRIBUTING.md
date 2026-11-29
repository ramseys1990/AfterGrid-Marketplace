# Contributing

M1 accepts data-only theme proposals once maintainers open submissions. Fork, create `themes/community.<namespace>.<name>/<version>/manifest.json` and `theme.json`, use the template and the [core theme contract](https://github.com/ramseys1990/AfterGrid/blob/main/docs/UI_OVERHAUL.md), and run local tests. No script, font, SVG, external asset, archive, or arbitrary CSS/JS is accepted. Include source provenance, attribution and redistribution rights, plus desktop/mobile light/dark evidence. State compatibility and disclose changes from prior versions. Reuse a package ID for updates; never replace a published version's bytes.

Metadata and repository tooling contributions use MIT; payloads retain their declared licenses and must permit intended distribution. Do not submit secrets, private household data, material you cannot redistribute or executable payloads. No contributor-provided trust labels.

Review checklist: validate schema and artifact hash, inspect source and license, verify ID ownership/version uniqueness, run pinned reference parser and contrast checks, verify target-core compatibility, render both modes, confirm no external requests and safe fallback, review update/removal/recovery behavior. A passing automated check does not publish or approve a package. Every new version requires human review. Maintainers record reviewer, immutable source commit and evidence. Reject incompatible or unsafe packages; defer support for any non-theme type.

Maintainers publish static catalog revisions through reviewed GitHub pull requests. Untrusted PR workflows have read-only permissions and no publication credentials. Data-only listings require no signing keys; executable community modules remain excluded. See SECURITY.md.
