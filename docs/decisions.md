# Decision log

## 2026-11-27 - Pipeline skeleton: Python adapters, GeoJSON output, OPERA first
**What:** One module per source under `registry/adapters/` (`fetch()` + `parse()`), a merge step with curated overrides and JSON Schema validation, output `dist/v1/registry.json` as GeoJSON with one point per deployment; OPERA is the only adapter. The 2025 Zenodo experiment files are removed.
**Why:** The widget reads GeoJSON directly, and one small file per source keeps adding a source cheap; standard library only for fetching and parsing, as each source is a single small file.
**Rejected:** Separate CSV tables plus a derived JSON (wait until datasets exist); a NEXRAD adapter (on hold, may never be needed for this project).

## 2026-12-04 - Output is committed and checked against main
**What:** The build writes `data/v1/registry.json`, which is committed; `registry/check.py` compares a pull request's file with the one on `main` (more than 5 deployments gone, a move over 1 km, a country change) and a test workflow runs it with the unit tests.
**Why:** Changes to the published data go through pull requests, as the master plan asks, so each one is reviewable and in the history.
**Rejected:** Publishing straight from the nightly job without committing (no review, no history).

## 2026-12-04 - Nightly harvest as one standing pull request
**What:** A scheduled workflow rebuilds the registry and, when the file changed, force-pushes one commit to the `harvest` branch and opens or updates a single pull request whose text lists the changes in words; a person merges it.
**Why:** Every change to the published data is reviewed and in the history, and an unmerged change does not pile up one pull request per night.
**Rejected:** A new pull request per night; auto-merge from day one (to revisit once the checks have proven themselves); a third-party pull request action (`gh` is on the runner).

## 2026-12-04 - Publish the data folder on GitHub Pages
**What:** Each merge to `main` that changes `data/` deploys the folder to Pages; the widget loads `/v1/registry.json` from there.
**Why:** An address that does not depend on the repository's layout or branch, updated only by reviewed merges.
**Rejected:** Loading the file from raw.githubusercontent.com or jsDelivr: no workflow, but the address is tied to the repo layout.
