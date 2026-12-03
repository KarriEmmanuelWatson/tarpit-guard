# Changelog

All notable changes to this project are listed here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Detect PyArmor-protected Python files and runtime folders ([#2](https://github.com/ManiraM-1/tarpit-guard/issues/2)).
- Add a reusable GitHub Actions composite action for scanning repositories ([#32](https://github.com/ManiraM-1/tarpit-guard/issues/32)).
- Detect js-confuser output with a new `hex_literal_tricks` marker (booleans and
  `undefined` written as `!0x1` / `void 0x0`), plus a matching `evidence` field.
- `benchmark/`: a reproducible benchmark on 92 real library files and 114
  obfuscated files from BLA, javascript-obfuscator, js-confuser and PyArmor.
- Benchmark comparison with obfuscation-detector, shown as a chart in the README.

### Fixed
- False alarms on ordinary libraries that use `fromCharCode`/`charCodeAt`
  (KaTeX, pdf.js, pako, crypto-js, jszip, xlsx, markdown-it, mermaid and others).
  Decoder loops now add to the weighted score but no longer force a TARPIT verdict on their own.

## [0.2.3] - 2026-11-30

### Added
- Spanish translation of the README (`README.es.md`).
- Direct unit tests for the detector's `_shannon_entropy`, `_clamp` and
  `_is_garbled` helpers (#14).
- `tarpit-guard --version` prints the installed version and exits.
- Claude Desktop extension: every release now attaches a one-click
  `tarpit-guard-<version>.mcpb` bundle (built by `mcpb/build.sh`).
- Claude plugin in `plugin/`: a `tarpit-check` skill that tells Claude to
  run the `tarpit-guard` CLI before reading suspicious code. Installable in Claude Code with
  `/plugin install tarpit-guard --marketplace ManiraM-1/tarpit-guard`.
- `PRIVACY.md` privacy policy.
- `Dockerfile` for running the MCP server in a container, and `glama.json`
  for the Glama directory listing.

### Changed
- MCP tools now describe every parameter, carry read-only annotations and
  clearer descriptions, and the server sends usage instructions to clients.
- The `[mcp]` extra now requires `fastmcp>=2.3`.

## [0.2.2] - 2026-11-28

### Added
- `tarpit-guard --mcp` starts the MCP server (same as `tarpit-guard-mcp`).
- `server.json` and an automatic step that publishes each release to the
  official MCP Registry as `io.github.ManiraM-1/tarpit-guard`.

## [0.2.1] - 2026-11-28

### Added
- `tarpit-guard-mcp` command to start the MCP server, plus a ready-to-paste
  MCP client config in the README.
- `SCHEMA.md`, documenting the `--json` output, and contract tests that keep it
  stable ([#6](https://github.com/ManiraM-1/tarpit-guard/pull/6)).
- CI that runs the corpus evaluation, a CLI smoke test, and the unit tests on
  Python 3.9 to 3.13, and checks that the package builds
  ([#9](https://github.com/ManiraM-1/tarpit-guard/pull/9)).
- Contributor guide, issue templates, code of conduct, security policy, pull
  request template, and this changelog.

### Changed
- A tarpit verdict now tells the agent to stop and skip the file (or flag it
  for a human) instead of suggesting sandboxed dynamic analysis. The README
  and the MCP tool description say the same. The `--json` shape is unchanged.

## [0.2.0] - 2026-11-27

First public release.

### Added
- Stdlib-only detection engine with no dependencies for the core.
- Categorical markers that benign code never produces: `_0x` identifier
  arrays, `Math.imul` opaque-predicate chains, runtime decoder loops, and `!![]`
  self-defending code.
- Ordinary minified bundles (jQuery, Lodash) are recognized as benign.
- Directory fingerprinting for known hardeners (BLA).
- CLI with `--json`, `--quiet`, `--threshold`, and CI-friendly exit codes.
- FastMCP server exposing `check_file`, `check_source`, and `scan_repo`.
- Labelled evaluation corpus and the `eval_corpus.py` regression harness.

[Unreleased]: https://github.com/ManiraM-1/tarpit-guard/compare/v0.2.3...HEAD
[0.2.3]: https://github.com/ManiraM-1/tarpit-guard/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/ManiraM-1/tarpit-guard/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/ManiraM-1/tarpit-guard/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/ManiraM-1/tarpit-guard/releases/tag/v0.2.0
