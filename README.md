<p align="center">
  <a href="https://github.com/ramseys1990/AfterGrid"><img src="docs/assets/aftergrid-marketplace-banner.svg" alt="AfterGrid Marketplace — Life beyond the grid." width="960"></a>
</p>

<p align="center">
  <strong>Discover more. Prepare your way. Build a more capable AfterGrid.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-9ECB85" alt="MIT license"></a>
  <a href="https://github.com/ramseys1990/AfterGrid/blob/main/docs/MARKETPLACE.md"><img src="https://img.shields.io/badge/status-active%20development-ECAA39" alt="Active development"></a>
  <a href="https://github.com/ramseys1990/AfterGrid-Marketplace/actions/workflows/source-checks.yml"><img src="https://github.com/ramseys1990/AfterGrid-Marketplace/actions/workflows/source-checks.yml/badge.svg?branch=main" alt="Marketplace source checks"></a>
  <a href="https://github.com/ramseys1990/AfterGrid"><img src="https://img.shields.io/badge/part%20of-AfterGrid-9ECB85" alt="Part of AfterGrid"></a>
</p>

<p align="center">
  <a href="#what-is-the-marketplace">About</a> ·
  <a href="#discover-the-catalog">Catalog</a> ·
  <a href="#getting-started">Get started</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#contributing">Contribute</a>
</p>

## What is the marketplace?

The AfterGrid Marketplace is the curated community repository for extending [AfterGrid](https://github.com/ramseys1990/AfterGrid), a free, open-source, self-hosted preparedness platform.

Our goal is to make useful additions easy to discover, review and install without requiring users to manage Docker commands, separate accounts or another server. Prepare online; keep using your installed resources locally when the internet is unavailable.

> **Development preview:** The theme, content and collection catalogs are live with Expedition and Harbor, two reviewed Wikipedia archives, a Liechtenstein offline map preset and the Offline Reference Starter collection. Native theme installation, content acquisition, and actual published ZIM/map snapshot and disconnected restore using native Kopia have passed disposable acceptance tests on the development core. Live WAN/LAN and full release acceptance remain in progress. The marketplace is optional and does not block AfterGrid's core operation.

## Discover the catalog

| Category | What to expect | Development status |
| --- | --- | --- |
| **Themes** | Community-created light and dark palettes for the AfterGrid portal | Development preview; Expedition listed |
| **Knowledge & education** | Curated offline reference libraries, guides and lessons | Development preview; two verified ZIM listings |
| **Maps** | Regional offline map and routing packs | Development preview; first map preset published; native routing verified |
| **Applications** | Reviewed optional applications using supported native deployment paths | Planned; separate security review required |
| **Collections** | Curated groups of compatible resources for specific preparedness needs | Offline Reference Starter; disposable native acceptance passed |

### First theme: Expedition

Forest-inspired greens, understated surfaces and high-contrast typography. Expedition includes both light and dark palettes using AfterGrid's existing theme system.

| Light palette | Dark palette |
| :---: | :---: |
| ![Expedition light palette](docs/assets/expedition-light.svg) | ![Expedition dark palette](docs/assets/expedition-dark.svg) |

*Palette illustrations derived from the exact source package, not live portal screenshots.*

**Version:** 1.0.0 · **License:** MIT · **Publisher:** AfterGrid

[View theme source](themes/community.aftergrid.expedition/1.0.0/) · [View catalog release](https://github.com/ramseys1990/AfterGrid-Marketplace/pull/7)

Expedition is listed in [catalog revision 2](catalog/index.json). The source, exact artifact integrity, and fixture-transport core installation tests passed. Actual connected and disconnected appliance acceptance remains in progress.

### Harbor

A maritime teal theme with light and dark palettes, created in the existing Theme Studio format. Minimum text contrast is 5.50:1 light and 5.59:1 dark. The actual core browser export, exact 806-byte artifact, local install and contributor source checks passed. [Source](themes/community.aftergrid.harbor/1.0.0/) · [Theme catalog revision 3](catalog/index.json) · MIT license.

### First content packs

| Pack | Category | Archive size |
| --- | --- | ---: |
| [Wikipedia: Knots](content/community.aftergrid.wikipedia-knots/1.0.0/) | Knowledge | 14.1 MB |
| [Wikipedia: Climate Change](content/community.aftergrid.wikipedia-climate/1.0.0/) | Education | 12.1 MB |

Both are English October 2026 Kiwix ZIM archives. The exact downloaded bytes, native indexing, removal/restoration and disconnected article reading were verified in disposable tests. General reference only; not certified rescue instruction or live weather forecasts. See [source and license review](docs/CONTENT_REVIEW.md) and [content catalog revision 3](content-catalog/index.json). The marketplace contains metadata only, not copies of the archives.

**[Liechtenstein — Offline Map](content/community.aftergrid.liechtenstein-map/1.0.0/)** uses the November 28, 2026 Protomaps build and a native regional estimate. The observed 4.44 MB test archive is not a promised download size. Map acquisition, local verification and disconnected re-verification passed. [Native Kopia acceptance](https://github.com/ramseys1990/AfterGrid/actions/runs/46284369226) recovered both published ZIMs and the map from exact read-only snapshots with the source repository unchanged. This is package-level recovery, not a full replacement appliance or physical LAN test. Actual Geofabrik acquisition, checksum verification, native graph build and offline driving, walking and cycling passed in [routing acceptance run 46294077511](https://github.com/ramseys1990/AfterGrid/actions/runs/46294077511). Provider connectivity remains intermittent. Native Resources supports routing acquisition; a curated routing marketplace listing has not been published. M2 development acceptance is complete; physical appliance and release gates remain separate.

### First collection: Offline Reference Starter

[Offline Reference Starter](collections/community.aftergrid.offline-reference-starter/1.0.0/) groups the two Wikipedia archives with optional Expedition. Shared Kiwix installation, partial failure and retry, and disconnected reading passed disposable native acceptance. [Collection catalog](collection-catalog/index.json).

## Getting started

### For AfterGrid users

The marketplace is designed to be accessed through the AfterGrid portal. It is **not a standalone application**, and there is no separate marketplace installation command.

1. Install AfterGrid using the [official quick-start guide](https://github.com/ramseys1990/AfterGrid#quick-start).
2. On a compatible development build containing the marketplace integration, sign in as administrator and open **Market** in the portal.
3. Refresh the catalog when internet access is available.
4. Browse compatible packages, review the details and confirm installation.
5. For themes, select your installed design in **Appearance**. For content, start Kiwix first, confirm the download, then use the existing Library and Downloads screens.

This is the intended user journey; not all steps have completed acceptance yet. Existing local theme imports and built-in themes remain available independently of marketplace publication. Downloaded resources require appropriate local storage and, where applicable, their native application.

### Designed for disconnected use

| While online | When disconnected |
| --- | --- |
| Refresh the curated catalog | Browse the last successfully cached listings |
| Download and verify selected packages | Use installed themes and prepared local resources |
| Review compatible updates and security notices | Keep installed resources without relying on a marketplace server |

A saved catalog is not a live availability or security check. New online installations require a fresh catalog check and verified package bytes. Installed resources remain local; catalog refresh never automatically installs a package.

## How it works

The initial marketplace is deliberately simple: one public GitHub repository, reviewed source submissions, a static versioned catalog, and AfterGrid's existing native validation and installation paths.

```mermaid
flowchart LR
    A["Community submission"] --> B["Maintainer review"]
    B --> C["Source validation"]
    C --> D["Curated GitHub catalog"]
    D --> E["AfterGrid portal"]
    E --> F["Local validation and install"]
```

Both catalogs use immutable package versions and SHA-256 checksums. AfterGrid retrieves reviewed metadata and theme bytes from a specific Git commit over HTTPS. Exact Kiwix archives are checked against official metadata and the reviewed size and checksum. Map/routing presets require native estimates and verification; they do not promise immutable bytes. A failed refresh preserves the last successfully validated catalog.

**Security boundary:** HTTPS and checksums do not independently authenticate a publisher against repository compromise. The initial scope is bounded declarative theme JSON and typed content metadata. Content is acquired from supported native providers, not arbitrary package-supplied URLs. No arbitrary CSS, scripts or executable modules are accepted. Community applications require a separate authenticated distribution and worker-security review before admission. No production signing keys, marketplace daemon or additional identity service are required for the initial data-only catalog.

See the [catalog and publication guide](docs/CATALOG.md), [package contract](docs/CONTRACT.md) and [security policy](SECURITY.md) for technical details.

## Roadmap

Marketplace development follows the AfterGrid roadmap. These milestones are sequencing targets, not promised release dates.

| Milestone | Focus |
| --- | --- |
| M1 | Catalog, offline cache, storefront and community themes |
| M2 | Curated knowledge, education and offline map packs |
| M3 | Reviewed application modules with restricted admission |
| M4 | Collections and shared dependency review |
| M5 | Community creation tools and Theme Studio |
| M6 | Verified portable packages and disconnected distribution |

Follow the [master marketplace plan](https://github.com/ramseys1990/AfterGrid/blob/main/docs/MARKETPLACE.md) for implementation evidence, current acceptance gates and remaining work. The marketplace is not required for the AfterGrid v1.0 appliance.

## Contributing

The marketplace is intended to grow through community submissions. The theme and typed content contracts are implemented; external package publication remains gated on maintainer review and repository protection verification.

Proposals should be useful, compatible with AfterGrid, properly licensed and safe to distribute. Every version must be reviewed; passing automated tests alone does not authorize publication.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for submission and review requirements.
- Use the [theme manifest template](templates/manifest.example.json) and [schema](schemas/theme-manifest-v1.schema.json).
- Review the [core theme guidelines](https://github.com/ramseys1990/AfterGrid/blob/main/docs/UI_OVERHAUL.md).
- Open an [issue](https://github.com/ramseys1990/AfterGrid-Marketplace/issues) for feedback or proposals.

Never submit passwords, tokens, private household data, unlicensed content or executable payloads.

### Repository layout

```text
catalog/       Static theme index and reviewed distribution targets
content-catalog/ Static typed content index
collection-catalog/ Static exact-reference collection index
collections/   Reviewed collection manifests
content/       Reviewed content metadata, by ID and version
themes/        Reviewed theme source packages, organized by ID and version
schemas/       Versioned package manifest contracts
templates/     Contributor starting templates
tools/         Offline validation and catalog preparation
tests/         Source, integrity and catalog regression tests
docs/          Contracts, publication guidance and branding assets
```

### Local validation

For contributors and maintainers, using Python 3.11+:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python tools/validate.py themes/community.aftergrid.expedition/1.0.0
python tools/static_catalog.py check catalog
python tools/check_content_catalog.py content-catalog
python tools/check_collection_catalog.py
```

The tools validate package metadata, exact bytes, theme compatibility with the pinned reference parser, and catalog integrity. Target-core validation and actual runtime acceptance remain separate requirements. For staging a new catalog revision, follow [docs/CATALOG.md](docs/CATALOG.md).

## Documentation

| Guide | Purpose |
| --- | --- |
| [AfterGrid](https://github.com/ramseys1990/AfterGrid) | Core project, installation and documentation |
| [Marketplace plan](https://github.com/ramseys1990/AfterGrid/blob/main/docs/MARKETPLACE.md) | Milestones, acceptance criteria and progress |
| [Package contract](docs/CONTRACT.md) | Supported theme metadata and payload format |
| [Content contract](docs/CONTENT_CONTRACT.md) | Exact archives and regional presets |
| [Content review](docs/CONTENT_REVIEW.md) | First source and licensing review |
| [Catalog publication](docs/CATALOG.md) | Static catalog, source review and integrity rules |
| [Contributing](CONTRIBUTING.md) | Submission and maintainer review process |
| [Security](SECURITY.md) | Vulnerability reporting and distribution boundaries |

## License

Marketplace tooling and repository documentation are released under the [MIT License](LICENSE). Individual packages retain their declared licenses and attribution requirements. Upstream applications, maps, media and other content retain their respective licensing terms.

---

<p align="center"><strong>AfterGrid</strong> · Life beyond the grid.</p>
<p align="center"><a href="https://github.com/ramseys1990/AfterGrid">Core project</a> · <a href="https://github.com/ramseys1990/AfterGrid-Marketplace/issues">Community feedback</a></p>
