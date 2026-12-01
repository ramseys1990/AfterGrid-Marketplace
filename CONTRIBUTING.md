# Contributing to AfterGrid Marketplace

Create a theme in AfterGrid **Appearance → Theme Studio**, or open **Market → Create a package** for content or collections on a compatible development build. Validate the draft and export JSON locally. Nothing in the builder publishes or installs a package. Submit a focused pull request against this repository after checking source and redistribution rights; external submissions remain subject to repository protection verification and maintainer review.

## Package submission

| Type | Source directory | Files |
|---|---|---|
| Theme | `themes/community.<namespace>.<name>/<version>/` | `theme.json`, `manifest.json` |
| Content | `content/community.<namespace>.<name>/<version>/` | `manifest.json` |
| Collection | `collections/community.<namespace>.<name>/<version>/` | `manifest.json` |

For a theme, choose a community ID, include light/dark palettes and an appropriate redistribution license, and keep the exported JSON bytes unchanged. A local.* ID is for local use. Private themes must not be submitted. Create its metadata with the offline command below. Content and collections use the exact canonical manifest exported by the builder. Select only existing reviewed resource versions; local theme IDs and unpublished resources are not collection dependencies.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
# Run from a trusted checkout. Replace example paths and source URL.
python tools/contributor_check.py theme-manifest path/to/theme.json \
  --source-url https://example.org/your-theme --core-min 0.8.26 \
  --core-max-exclusive 1.2.0 > path/to/manifest.json
python tools/contributor_check.py check theme path/to/theme-directory
python tools/contributor_check.py check content path/to/content-directory
python tools/contributor_check.py check collection path/to/collection-directory
python -m unittest discover -s tests -v
```

Theme metadata creation hashes the original payload bytes. Content and collection metadata use canonical JSON, not manually edited formatting. Passing validation does not prove upstream archive availability, licensing, identity, or permission to publish. Do not submit ZIMs, private household data, secrets, arbitrary CSS/JS, remote assets, or files that cannot be redistributed. Keep published versions immutable; use a new version for changes.

## Optional application proposals

Open an issue rather than providing a runnable module for immediate installation. Describe purpose, upstream repository and license, exact release/image digest and architecture, native port/readiness, permissions and persistent data, login/first setup, offline behavior, backup/restore, upgrade and uninstall. Disclose dependency/security findings and provide reproducible acceptance evidence. A proposal is not an executable package or admission record. No arbitrary Compose, shell commands, host mounts or elevated permissions may be supplied through the Marketplace. Core-shipped review and the independent release gate remain mandatory.

## Maintainer review

Verify ownership, version uniqueness, exact source commit, checksums, attribution and redistribution rights, compatible target core, and actual native behavior. For themes, render both modes on desktop/mobile, check contrast, fallback and no external requests. For collections, independently resolve all exact members and verify shared dependencies and retry behavior. Check source and catalog transition with existing tools; stage a separate reviewed static catalog revision. Never auto-publish an untrusted PR; no publication credentials in PR workflows. See [catalog publication](docs/CATALOG.md) and [security](SECURITY.md).
