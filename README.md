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

> **Development preview:** Catalog revision 2 is live with Expedition, our first reviewed theme. Theme discovery, local caching and native installation are merged into AfterGrid's development source; automated exact-package installation and restore tests passed. Live WAN/LAN and full release acceptance remain in progress. The marketplace is optional and does not block AfterGrid's core operation.

## Discover the catalog

| Category | What to expect | Development status |
| --- | --- | --- |
| **Themes** | Community-created light and dark palettes for the AfterGrid portal | Development preview; Expedition listed |
| **Knowledge & education** | Curated offline reference libraries, guides and lessons | Planned |
| **Maps** | Regional offline map and routing packs | Planned |
| **Applications** | Reviewed optional applications using supported native deployment paths | Planned; separate security review required |
| **Collections** | Curated groups of compatible resources for specific preparedness needs | Planned |

### First theme: Expedition

Forest-inspired greens, understated surfaces and high-contrast typography. Expedition includes both light and dark palettes using AfterGrid's existing theme system.

| Light palette | Dark palette |
| :---: | :---: |
| ![Expedition light palette](docs/assets/expedition-light.svg) | ![Expedition dark palette](docs/assets/expedition-dark.svg) |

*Palette illustrations derived from the exact source package, not live portal screenshots.*

**Version:** 1.0.0 · **License:** MIT · **Publisher:** AfterGrid

[View theme source](themes/community.aftergrid.expedition/1.0.0/) · [View catalog release](https://github.com/ramseys1990/AfterGrid-Marketplace/pull/7)

Expedition is listed in [catalog revision 2](catalog/index.json). The source, exact artifact integrity, and fixture-transport core installation tests passed. Actual connected and disconnected appliance acceptance remains in progress.

## Getting started

### For AfterGrid users

The marketplace is designed to be accessed through the AfterGrid portal. It is **not a standalone application**, and there is no separate marketplace installation command.

1. Install AfterGrid using the [official quick-start guide](https://github.com/ramseys1990/AfterGrid#quick-start).
2. On a compatible development build containing the marketplace integration, sign in as administrator and open **Market** in the portal.
3. Refresh the catalog when internet access is available.
4. Browse compatible packages, review the details and confirm installation.
5. For themes, select your installed design in **Appearance**.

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

The catalog uses immutable package versions and SHA-256 checksums. AfterGrid resolves the curated repository to a specific commit and retrieves the corresponding catalog and package bytes from that commit over HTTPS. A failed refresh preserves the last successfully validated catalog.

**Security boundary:** HTTPS and checksums do not independently authenticate a publisher against repository compromise. The initial scope is strictly bounded, declarative theme JSON — no arbitrary CSS, scripts, archives, external assets or executable modules. Community applications require a separate authenticated distribution and worker-security review before admission. No production signing keys, marketplace daemon or additional identity service are required for the initial data-only catalog.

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

The marketplace is intended to grow through community submissions. The initial theme contract is implemented; external package publication remains gated on maintainer review and repository protection verification.

Proposals should be useful, compatible with AfterGrid, properly licensed and safe to distribute. Every version must be reviewed; passing automated tests alone does not authorize publication.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for submission and review requirements.
- Use the [theme manifest template](templates/manifest.example.json) and [schema](schemas/theme-manifest-v1.schema.json).
- Review the [core theme guidelines](https://github.com/ramseys1990/AfterGrid/blob/main/docs/UI_OVERHAUL.md).
- Open an [issue](https://github.com/ramseys1990/AfterGrid-Marketplace/issues) for feedback or proposals.

Never submit passwords, tokens, private household data, unlicensed content or executable payloads.

### Repository layout

```text
catalog/       Static versioned index and reviewed distribution targets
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
```

The tools validate package metadata, exact bytes, theme compatibility with the pinned reference parser, and catalog integrity. Target-core validation and actual runtime acceptance remain separate requirements. For staging a new catalog revision, follow [docs/CATALOG.md](docs/CATALOG.md).

## Documentation

| Guide | Purpose |
| --- | --- |
| [AfterGrid](https://github.com/ramseys1990/AfterGrid) | Core project, installation and documentation |
| [Marketplace plan](https://github.com/ramseys1990/AfterGrid/blob/main/docs/MARKETPLACE.md) | Milestones, acceptance criteria and progress |
| [Package contract](docs/CONTRACT.md) | Supported theme metadata and payload format |
| [Catalog publication](docs/CATALOG.md) | Static catalog, source review and integrity rules |
| [Contributing](CONTRIBUTING.md) | Submission and maintainer review process |
| [Security](SECURITY.md) | Vulnerability reporting and distribution boundaries |

## License

Marketplace tooling and repository documentation are released under the [MIT License](LICENSE). Individual packages retain their declared licenses and attribution requirements. Upstream applications, maps, media and other content retain their respective licensing terms.

---

<p align="center"><strong>AfterGrid</strong> · Life beyond the grid.</p>
<p align="center"><a href="https://github.com/ramseys1990/AfterGrid">Core project</a> · <a href="https://github.com/ramseys1990/AfterGrid-Marketplace/issues">Community feedback</a></p>
