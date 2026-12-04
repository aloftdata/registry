# registry

Builds the data behind the Aloft radar registry: one GeoJSON file with a point
per deployment (a radar at a place for a period), read by the
[radar registry widget](https://github.com/aloftdata/deploy-map).

## How it works

- `registry/adapters/`: one module per source. Each has `fetch()`, which
  downloads the source, and `parse()`, which turns it into deployments.
- `sources.toml`: the adapters that run.
- `curated/overrides.csv`: corrections by hand (`deployment_id`, `field`,
  `value`). They always win over a harvested value. The value is JSON, so
  `51`, `null` and `["a"]` keep their type; anything else is text.
- `registry/merge.py`: combines the adapters, applies the corrections, sorts,
  and checks the result against `schema/registry.schema.json`.
- `registry/build.py`: runs it all and writes `data/v1/registry.json`.
- `registry/check.py`: compares a new output with the previous one and reports
  changes that look like a mistake in a source.

The output is committed, and deterministic: the same sources give the same
file, so a change in a source shows up as a diff in a pull request.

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

## Nightly harvest

Every night, and on a manual run, the `Harvest` workflow rebuilds the registry
from its sources. When the result differs from the file on `main`, it opens a
pull request from the `harvest` branch, or updates the one already open. The
pull request's text lists what was added, removed and changed, with anything
the sanity checks flag at the top. Nothing is merged automatically.

Two settings are needed on the repository:

- "Allow GitHub Actions to create and approve pull requests" (Settings,
  Actions, General).
- A secret `HARVEST_TOKEN`: a GitHub App or fine-grained token with write
  access to contents and pull requests. Without it the harvest still opens its
  pull request, but the `Test` workflow does not run on it.

## Publication

Every merge to `main` that changes `data/` publishes the folder to GitHub
Pages (the `Publish` workflow). The registry is served at:

    https://aloftdata.github.io/registry/v1/registry.json

Any website can load it. A change can take about ten minutes to show, because
GitHub Pages caches files. The repository's Pages source must be "GitHub
Actions" (Settings, Pages).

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
