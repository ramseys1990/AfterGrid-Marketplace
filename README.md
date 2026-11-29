# AfterGrid Marketplace

Life beyond the grid.

Curated, offline-first modules, content, maps, themes and collections for [AfterGrid](https://github.com/ramseys1990/AfterGrid).

Status: foundation development; static catalog foundation; no installable marketplace packages are listed yet. See the [marketplace roadmap](https://github.com/ramseys1990/AfterGrid/blob/main/docs/MARKETPLACE.md).

## Repository layout

- `schemas/`: draft v1 source manifest contract (theme only).
- `templates/`: example source manifest; placeholder fields must be replaced.
- `tests/fixtures/`: non-published test payloads.
- `docs/`: review and trust model.
- `tools/`: offline checks (no download or execution).
- `themes/<id>/<version>/`: reserved for reviewed theme submissions, reviewed source packages.

Modules, content, maps and collections will gain typed contracts in later milestones. No arbitrary code, Compose or package archives are admitted in M1.

## Local validation

With Python 3.11+ and a development environment: `python -m pip install -r requirements-dev.txt`, then `python -m unittest discover -s tests -v`. Validate a proposed theme directory with `python tools/validate.py path/to/version`. Checks validate source metadata and exact local bytes and invoke a pinned reference copy of the core theme parser. They do not establish publisher trust, target-core runtime acceptance or package readiness. The existing AfterGrid theme importer remains authoritative. See [CONTRIBUTING](CONTRIBUTING.md) and [security policy](SECURITY.md).

## Catalog candidates (M1.2)

The offline candidate builder in `tools/catalog.py` consumes an explicit review list and checked theme submissions. It produces deterministic **unsigned** candidate metadata and preserves version history across delisting. See [catalog design](docs/CATALOG.md). Candidates are not approved distribution metadata. The initial static catalog is `catalog/index.json`; it contains no listings. Maintainer-reviewed pull requests are the publication path, with HTTPS, SHA-256 and strict local validation. TUF signing infrastructure is deferred until executable community modules require a separate security decision. See [static catalog publication](docs/CATALOG.md).
