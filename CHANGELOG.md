# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 0.7.0+landmark.3 - 2026-12-29
### Fixed
- AG Grid's "AG Grid found N warnings" box no longer covers grids in the released bundle. `ValidationModule` was registered in every build, and since AG Grid 36 it draws that box; it is now enabled in development builds only (`webpack --mode development`). In the released bundle, AG Grid's own warnings reach the browser console as a code and a link, and its option checks and deprecation notices, which come from that module, no longer run. A browser test covers the box.

## 0.7.0+landmark.2 - 2026-12-18
### Fixed
- A standalone `AgChartsJS` chart no longer goes blank when the `agcharts-theme` event fires (a light/dark switch) or when it mounts with `window.AGCHART_THEME_RESOLVER` set. AG Charts `update()` replaces the whole options, so the theme is now applied together with the chart's current options instead of alone. A browser test covers the switch.

## 0.7.0+landmark.1 - 2026-12-07
### Added
- (none)
### Changed
- Updated the bundled AG Grid packages (community, enterprise, react) to 36.3.0 and AG Charts packages to 14.3.0.
- `AgGridJS` calls `enableDevValidations()` in non-production builds and still registers `ValidationModule` explicitly, because AG Grid 36 no longer includes it in `AllCommunityModule`.
- Updated the browser test selector for the AG Grid 36 DOM (`.ag-center-cols-container` was replaced by the single scrolling container).
- README notes that `createTheme()` themes built on AG Grid 36 need `.withPart(buttonStyleQuartz).withPart(columnDropStyleBordered)` for button and column-drop styles, and that `fontWeight` now defaults to 400.
### Fixed
- (none)

## 0.6.4 - 2026-04-02
### Fixed
- Registered the correct AG Charts 13 aggregate modules in `AgChartsJS` so standalone bar/line charts initialize successfully after the AG Charts upgrade.

## 0.6.3 - 2026-04-02
### Changed
- Updated the default bundled AG Grid packages to 35.2.0 and AG Charts packages to 13.2.0.
- Switched the publish workflow back to tag-push releases so pushing `vX.Y.Z` matches the documented release process.

### Fixed
- Brought package metadata and `package-lock.json` back into sync so release builds use the documented default AG versions.
- Memoized SSRM column patching in `AgGridJS` to prevent row group state resets on sort-triggered renders.

## 0.4.1 - 2025-11-25
### Added
- `set_default_props([...])` helper to apply a default registerProps list across all grids.

### Changed
- Release workflow now runs on tag pushes (with manual dispatch) and the repo docs reflect that flow.
- Fixed Node cache path in CI/Release workflows so dependency caching resolves correctly.

## 0.4.0 - 2025-11-25
### Added
- CI workflows for lint/tests and tag-based PyPI publishing.
- Single-source version file with sync script for Python/JS metadata.
- Contributor guide, code of conduct, and make targets for common tasks.
- `registerProps` support to opt-in to custom Dash props (e.g., `cellDoubleClicked`).
- VERSION file for builds that avoid importing the package.

### Changed
- Packaging metadata moved to `pyproject.toml` (PEP 621) with optional dev/test extras.
- `cellClicked`/`editedCells` emission now gated by `registerProps` to avoid unintended props; register them for backward compatibility.
