# Changelog

All notable changes to this project are documented in this file.

## Unreleased

### Added
- `@gluondb/mcp`, a stdio-to-HTTP bridge that connects stdio-only MCP clients
  to the GluonDB MCP endpoint. It is versioned separately and released on its
  own `mcp-v*` tags.

## [0.2.0] - 2026-12-24

Applies to `gluondb` (Python) and `@gluondb/sdk` (TypeScript).

### Added
- Query results report whether they are complete: `truncated`, `truncation_reason` and
  `total_rows_before_truncation` in both SDKs, plus the full `meta` in Python.
- `result.require_complete()` (Python) and `requireComplete(response)` (TypeScript)
  raise `IncompleteResultError` for a partial result or unknown completeness.
- Typed Dashboard v2 builders in TypeScript and in synchronous and asynchronous
  Python: `dashboards.list()`, `dashboards.create()` and `dashboards.get_draft()` /
  `getDraft()`. API keys author and preview drafts only. A signed-in user reviews and
  publishes them at the draft's `editor_url` / `editorUrl`.
- Draft edits use optimistic concurrency. `DashboardConflictError` reports the current
  content hash or draft version when another edit came first, and
  `RevisionChangedError` reports the current published revision.
- Dashboard document and operation types generated from the canonical GluonDB JSON
  Schemas.
- API errors keep the server's structured details: `error`, `details` and
  `retry_after_ms` / `retryAfterMs` on `GluonAPIError`.
- Example scripts that build a dashboard draft, in `examples/`.

### Changed
- Python emits `PartialResultWarning` when the server returns a partial result. The
  result is still returned, unless your code or test runner turns warnings into errors.
- Python now depends on `typing-extensions>=4.4`.

### Fixed
- Python raises `GluonAPIError` for an error response whose body is not JSON, instead of
  a JSON decoding error.
- Successful responses with no body no longer fail to parse.

## [0.1.0] - 2026-04-03

### Added
- Package-specific README files for Python and TypeScript SDKs.
- Apache-2.0 license files for root, Python package, and TypeScript package.
- `py.typed` marker for Python typing support.
- GitHub Actions CI and release workflows for npm and PyPI publishing.
- Release process documentation in `RELEASE.md`.

### Changed
- SDK metadata updated for Apache-2.0 licensing.
- TypeScript publish configuration updated for public scoped publishing.
- Smoke-test default API endpoint normalized to `https://api.gluondb.com`.
- Repository `.gitignore` hardened for SDK project hygiene.
