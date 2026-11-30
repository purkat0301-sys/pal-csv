> **Need to see whether a pallet is still within the height and weight you planned, before it is loaded? Start here.**
> pal-csv reads height (cm) and weight (kg) from a packing CSV and compares them with planning maxima (180 cm and 1,000 kg by default). The defaults are common warehouse figures, not a legal pallet rating.

<div align="center">

# pal-csv

**Is this pallet still within the height and weight you planned?**

[![CI](https://github.com/purkat0301-sys/pal-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/pal-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="pal-csv reporting a pallet over the planning height, one over the planning weight, an empty height and a non-numeric weight" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A packing list can still show a 200 cm stack against a 180 cm trailer plan, or a 1,200 kg pallet against a 1,000 kg floor limit. pal-csv is a local check on that CSV.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/pal-csv

pal-csv pallets.csv
pal-csv pallets.csv --max-height 180 --max-weight 1000
```

Default columns (with aliases): `height` / `height_cm`, `kg` / `weight` / `gross`, optional `pallet` / `pallet_id`, optional `sku`. Either height or weight is enough; both are checked when present.

Planning maxima, common warehouse figures, not a legal rating of any one pallet type:

| Limit | Default | Why this number |
|---|---|---|
| Height | 180 cm | A common trailer / racking planning height |
| Weight | 1,000 kg | A common planning figure (many pallet types are rated 1,500 kg) |

Confirm the actual trailer, rack and pallet rating before loading. `--max-height` and `--max-weight` override the defaults.

## What it checks

| Code | Meaning |
|---|---|
| `over-height` | Height is above `--max-height` |
| `over-weight` | Weight is above `--max-weight` |
| `missing-height`, `missing-weight`, `bad-height`, `bad-weight`, `bad-number` | A present column is empty, not positive, or not a number |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/pal-csv
- run: pal-csv pallets.csv --max-height 180 --max-weight 1000
```

## Limitations

- The defaults are planning figures, not a European Pallet Association rating, and not a trailer legal limit.
- Footprint (1,200 x 800 mm and similar) is not checked in 0.1.0.
- Heights are centimetres and weights are kilograms.
- Tested on made-up files, not on a live warehouse extract.

## Compared with other options

[payload-csv](https://github.com/purkat0301-sys/payload-csv) checks cargo kg against a container payload. pal-csv checks each pallet against a height and weight cap. A GitHub search on 2026-12-01 found no dedicated pallet-height-and-weight CSV linter. Related: [pack-csv](https://github.com/purkat0301-sys/pack-csv), [cube-csv](https://github.com/purkat0301-sys/cube-csv), [dim-csv](https://github.com/purkat0301-sys/dim-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
