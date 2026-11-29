# Marketplace static catalog (M1.2)

Status: simplified, operator-approved distribution model. Non-executable data packages only; initially themes. No production signing keys, release service, extra daemon or runtime TUF dependency. Existing TUF tests are retained as development-only evidence for a later executable-module security review.

## Publication

One reviewed public GitHub repository is the initial trust boundary. Maintain a protected main branch with human approval of every listing/version and read-only PR validation; repository settings must be verified before admitting external submissions. No auto-publishing from an untrusted workflow, no marketplace accounts and no arbitrary catalog URLs. Maintainers can prepare a release with the existing source-commit review records and `tools/static_catalog.py stage`. The output is one small index with catalog and advisories plus content-addressed theme JSON files. Stage outside the source tree, inspect the output, replace the catalog directory in a focused PR, validate against the prior main revision and merge. No signing workflow or separate hosting is necessary.

The index resides at `catalog/index.json`; targets are relative to that directory (e.g. `themes/<sha256>.json`). Client must resolve the public main branch to one exact commit through the official GitHub endpoint, then fetch the index and targets from that same commit using HTTPS on the fixed repository origin. No arbitrary redirects, arbitrary upstream links or mutable per-file branch lookups. A future content importer will have its own reviewed upstream rules. The core uses size bounds, checksums, compatibility and native validation; no package bytes are executable. GitHub authentication of transport and review policy are not independent publisher signatures: a compromised maintainer/repository could replace both metadata and checksums. This is the explicit limited-scope tradeoff; do not extend it to executable modules.

Catalog revision 1 starts empty. Fixtures are not listings. The candidate builder, immutable source binding and history remain in use. Existing catalog and advisory documents are combined in one index; advisories are cumulative curated records, not independently signed. Same-revision mutations, older revisions, historical changes and missing prior revocations must be rejected when previous trusted-by-origin state exists. A fresh client cannot independently prove freshness or recover from compromised GitHub authority. Preserve installed resources and data on delisting/revocation, warn locally and refuse new installation or update of affected versions.

## Maintainer commands

In a trusted clone, independently record approved source commit and manifest SHA-256 for each package. Supply the full reviewed release commit and previous main index to the staging command:

```sh
python tools/static_catalog.py stage --repo . --release-commit FULL_COMMIT_SHA \
  --approved /path/to/approved.json --revision 2 \
  --generated-at YYYY-MM-DDTHH:MM:SSZ --revoked /path/to/revoked.json \
  --previous catalog/index.json --output /path/to/new-catalog
python tools/static_catalog.py check /path/to/new-catalog --previous catalog/index.json
```

Approval and revocation inputs are JSON arrays. Approval records are id, version, source_commit, manifest_sha256; revocations are id, version, artifact_sha256, reason. Staging verifies approved source/release Git blobs, ancestry, exact bytes, manifest and native reference parser; it does not prove maintainer identity. The reviewer remains responsible for verifying approval provenance, licensing, accessibility and real target-core compatibility. Publication is the subsequent reviewed GitHub merge, not execution of this command.

## Deferred security work

TUF root/key rotation, threshold signing, protected signing workflows and authenticated executable distribution are retained as future design/test evidence, not requirements for the first data-only storefront. M3 must not admit downloaded Compose or executable modules until a separately reviewed authenticated distribution model or core-shipped reviewed definitions enforce the worker boundary. Existing TUF fixture tests remain useful and are not runtime dependencies.

## Client acceptance

Explicit refresh, atomic last-known-good cache, revision/history checks, fixed-origin commit-pinned fetch, bounded timeout/size, strict parsing, compatibility, checksum and actual core import tests. Cached browsing and installed resources must work offline. Show last successful refresh, stale/unknown state; require fresh successful catalog check before online installs; never pretend offline warnings are current. No automatic installs. No production use until these paths are tested.
