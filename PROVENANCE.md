# Upstream Sources & Fork Provenance

This repository is a combined portable integration of two open-source projects.
GitHub does not support a fork with multiple parents, so each upstream project is forked
separately under `firewelly`, clearly labelled with its upstream source, and the integration
work is maintained together in this repository:

| Component | Upstream source | Fork in this account | Version / License | Role in this project |
|---|---|---|---|---|
| UGENE | [ugeneunipro/ugene](https://github.com/ugeneunipro/ugene) | [firewelly/ugene](https://github.com/firewelly/ugene) (fork of `ugeneunipro/ugene`) | 53.1 / GPL-2.0 | Base desktop application, Workflow Designer runtime, external-tool execution |
| OpenCloning | [OpenCloning/OpenCloning](https://github.com/OpenCloning/OpenCloning) | [firewelly/OpenCloning](https://github.com/firewelly/OpenCloning) (fork of `OpenCloning/OpenCloning`) | 3.5.0 / MIT | Cloning backend/API, React web frontend (built), MCP server package |
| Unified project | — | [firewelly/ugene-opencloning](https://github.com/firewelly/ugene-opencloning) | GPL-2.0 + MIT components | Combined portable package, bridge, workflows, launcher, web host, docs, release |

## What lives where

- `firewelly/ugene` — GitHub fork of UGENE (`master`), with an added `PORTABLE_FORK.md`
  provenance marker. UGENE core sources are not modified; the integration adds a separate
  plugin (`integrations/ugene-plugin/`): branch `feat/opencloning-plugin` is the plugin on top of
  upstream `master` (upstream PR [ugeneunipro/ugene#2072](https://github.com/ugeneunipro/ugene/pull/2072)),
  branch `53.1-opencloning-plugin` is tag `53.1` plus the plugin — the complete corresponding
  source of the UGENE binaries shipped in the v1.2.0 Windows package.
- `firewelly/OpenCloning` — GitHub fork of OpenCloning (`master`), with an added
  `PORTABLE_FORK.md` provenance marker. Branch `feat/local-import-api` adds the generic
  `/local_import` API and frontend inbox polling (upstream PR
  [OpenCloning/OpenCloning#359](https://github.com/OpenCloning/OpenCloning/pull/359); the same
  commits are stored as a patch in `integrations/opencloning-local-import/`). Branch
  [`portable-geneious-theme`](https://github.com/firewelly/OpenCloning/tree/portable-geneious-theme)
  is that branch plus the portable-only Geneious theme overlay (`geneious-theme.js` and its
  `index.html` script tag) used to build the bundled frontend; it is not part of the upstream
  PR. The integration consumes the patched `opencloning` Python package (vendored into the
  portable runtime) and the built frontend.
- `firewelly/ugene-opencloning` (this repository) — all integration artifacts:
  - `bridge/`: `oc-bridge.exe` + `opencloning_bridge.py` (in-process OpenCloning API bridge)
  - `config/`: UGENE external tool XML/`.etc`, 10 workflow templates, portable docs, MCP scripts,
    `config/web/`: local OpenCloning web server + built frontend, `config/linux/`: Linux UGENE.ini and
    Linux custom external tool XML
  - `launcher/`: Windows WinForms launcher source and compiled exe, plus the Linux Tkinter launcher
    (`Launcher.py` + shared `languages.json`; 10 workflows, local web app, tools, 8 UI languages)
  - `skill/`: `vector-design` and `plasmid-map` skills
  - `scripts/`, `tests/`: generators, portable/zip builders, smoke + E2E + GUI tests
  - `manual/` (inside the release package): merged offline manuals (UGENE 740 pages + OpenCloning docs +
    customization manual, release notes and skills)

## Provenance notes

- Forks were created from the upstream default branches (`master`) and are linked by GitHub's
  "forked from" relation; each fork additionally contains `PORTABLE_FORK.md` pointing back to its
  upstream and to this unified repository.
- Upstream issue/feature proposal: [ugeneunipro/ugene#2054](https://github.com/ugeneunipro/ugene/issues/2054).
- License texts: UGENE GPL-2.0, OpenCloning MIT (see `THIRD_PARTY_LICENSES/`).

## Windows UGENE source build (v1.2.0)

Since v1.2.0 the Windows package ships UGENE binaries compiled from source instead of the
prebuilt official distribution:

- Source: [ugeneunipro/ugene](https://github.com/ugeneunipro/ugene) tag `53.1` plus the
  OpenCloning plugin (`integrations/ugene-plugin/`, copied to `src/plugins/opencloning`), or
  directly branch [`53.1-opencloning-plugin`](https://github.com/firewelly/ugene/tree/53.1-opencloning-plugin)
  of the fork (`git clone -b 53.1-opencloning-plugin https://github.com/firewelly/ugene`).
- Toolchain: Qt 5.15.2 (msvc2019_64) + MSVC 2022 x64, CMake/Ninja, Release; clean rebuild of
  all 2,984 targets by `scripts/build_ugene_source.cmd`.
- Packaging: `scripts/build_portable.py --ugene-build <build>/dist` replaces every UGENE
  executable, library and plugin (import libraries, symbol files and developer test plugins are
  skipped) and writes `UGENE-BUILD-INFO.txt` listing the replaced files. Qt runtime DLLs, sample
  data and bundled third-party tools still come from the official UGENE 53.1 package.
- License: GPL-2.0 (or later); the complete corresponding source is the public `53.1` tag plus
  the plugin source in this repository.

## Linux x86_64 portable build

The Linux release (`dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz`) is built
from the same integration artifacts with platform-specific wrappers:

- UGENE: official `ugene-53.1-linux-x86-64.tar.gz` release (GPL-2.0).
- Python runtime: python-build-standalone CPython 3.12.16 (Linux x86_64) with the same pinned
  OpenCloning 3.5.0 / opencloning-mcp 0.1.0 dependency set as the Windows runtime.
- `bridge/oc-bridge` (bash wrapper), `config/linux/UGENE.ini`, `config/linux/CustomExternalToolConfig/opencloning_bridge.xml`,
  `launcher/Launcher.py` + `languages.json`, `config/portable/create_shortcuts_linux.py`,
  `scripts/build_portable_linux.py`, `scripts/make_portable_linux_tarball.py`, `tests/e2e_linux_test.py`.
