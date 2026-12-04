# registry

Builds and publishes the data behind the Aloft radar registry: one GeoJSON file
with a point per deployment (a radar at a place for a period), read by the
[radar registry widget](https://github.com/aloftdata/deploy-map).

The published file: <https://aloftdata.github.io/registry/v1/registry.json>

## Code and data in one repository

This repository holds two things:

- **The code** that builds the registry from its sources (`registry/`,
  `sources.toml`, `schema/`, `tests/`).
- **The data** it produces, `data/v1/registry.json`, committed like any other
  file, together with the corrections made by hand (`curated/overrides.csv`).

The data is committed on purpose. Every change to it shows as a diff, is
reviewed in a pull request, and can be reverted. What is on `main` is what is
published, nothing else.

The build is deterministic: the same sources give the same file. So the file
only changes when a source, a correction or the code changed.

## The path of a change

```mermaid
flowchart LR
  sources[Sources] --> build[Build]
  curated[Corrections by hand] --> build
  build --> pr[Pull request]
  pr -- reviewed and merged --> main[main]
  main --> pages[Published file]
  pages --> widget[Registry widget]
```

Nothing reaches the published file without a person merging a pull request.

## What runs when

Three GitHub Actions workflows, in `.github/workflows/`:

| Workflow | When | What it does | Changes the published file? |
|---|---|---|---|
| `Test` | Every pull request, every push to `main` | Runs the tests. On a pull request, also runs the [sanity checks](#sanity-checks) on the data | No |
| `Harvest` | Every night, or started by hand | Rebuilds the registry from its sources. If the file changed, opens one pull request, or updates the one already open | No, it only proposes |
| `Publish` | A merge to `main` that changes `data/` | Puts `data/` on GitHub Pages | Yes |

A change can take about ten minutes to show after `Publish`, because GitHub
Pages caches files.

## Common tasks

**A harvest pull request is open.** A source changed. The pull request's text
lists what was added, removed and changed, with anything the sanity checks
flag at the top. Merge it if the changes look right. If a source is wrong, add
a correction (below) or leave the pull request open: the next night updates
it.

**Correct a value by hand.** Add a line to `curated/overrides.csv`
(`deployment_id`, `field`, `value`), run the build, and open a pull request
with both files. A correction always wins over a harvested value.

**Change the code.** Open a pull request as usual. If the change alters the
output, run the build and commit the new `data/v1/registry.json` with it.

## The code

- `registry/adapters/`: one module per source. Each has `fetch()`, which
  downloads the source, and `parse()`, which turns it into deployments.
- `sources.toml`: the adapters that run.
- `curated/overrides.csv`: the corrections by hand. The value is JSON, so
  `51`, `null` and `["a"]` keep their type; anything else is text.
- `registry/merge.py`: combines the adapters, applies the corrections, sorts,
  and checks the result against `schema/registry.schema.json`.
- `registry/build.py`: runs it all and writes `data/v1/registry.json`.
- `registry/check.py`: compares a new output with the previous one and reports
  changes that look like a mistake in a source.
- `registry/summary.py`: writes the text of the harvest pull request.

## Sanity checks

On a pull request that changes `data/v1/registry.json`, the new file is
compared with the one on `main`. The check fails when:

- more than 5 deployments disappeared,
- a deployment moved by more than 1 km,
- a deployment changed country.

The limits are constants at the top of `registry/check.py`. A failing check is
a request to look, not a verdict: when the change is real, merge anyway.

## Sources

| Adapter | Source | Gives |
|---|---|---|
| `opera` | [OPERA radar database](https://www.eumetnet.eu/activities/observations-programme/current-activities/opera/) (EUMETNET) | European weather radars |

Rows of the OPERA database without an ODIM code or without a position are
left out.

## Repository settings

The workflows need three settings on GitHub:

- "Allow GitHub Actions to create and approve pull requests" (Settings,
  Actions, General), for `Harvest`.
- A secret `HARVEST_TOKEN`: a GitHub App or fine-grained token with write
  access to contents and pull requests. Without it `Harvest` still opens its
  pull request, but `Test` does not run on it.
- Pages source set to "GitHub Actions" (Settings, Pages), for `Publish`.

## Usage

With [uv](https://docs.astral.sh/uv/):

```
uv run python -m registry.build
uv run pytest
uv run python -m registry.check old.json data/v1/registry.json
uv run python -m registry.summary old.json data/v1/registry.json
```

The tests run on a saved sample of each source (`tests/data/`), never on the
network.

## Adding a source

Add a module to `registry/adapters/` with `fetch()` and `parse()`, a sample and
tests in `tests/`, and its name to `sources.toml`.
