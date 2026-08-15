# Data Sources — `data/raw/uhi_training.csv`

## Source used

| Field | Value |
|---|---|
| Dataset | 2025 EY Open Science AI & Data Challenge — "Cooling Urban Heat Islands" training data |
| Contents | Ground-traverse UHI Index values, Bronx & Manhattan (NYC), 24 July 2021 |
| Exact URL fetched | <https://raw.githubusercontent.com/ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge/main/Training_data_uhi_index_2025-02-18.csv> |
| Mirror repository | <https://github.com/ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge> |
| Original file name | `Training_data_uhi_index_2025-02-18.csv` (the officially corrected release) |
| Date fetched | 2026-08-15 |
| Saved as | `data/raw/uhi_training.csv` (byte-for-byte copy, no transformation) |
| SHA-256 | `c25be1daa0390f5444c12facdb1d7c975ddc1daeca7c7adb0583ff72a08a16fb` |
| Size | 597,694 bytes — 11,229 data rows + 1 header |

## Why this source

The official EY data-description page

<https://challenge.ey.com/challenges/the-2025-ey-open-science-ai-and-data-challenge-cooling-urban-heat-islands-external-participants/data-description>

was attempted first by `scripts/fetch_dataset.py`. The page responds, but the
challenge portal exposes no downloadable training CSV without a participant
login, so the fetch falls through to the public mirrors.

Among the mirrors, this one publishes the corrected `2025-02-18` file name
verbatim, which is the version the challenge organisers issued to replace the
earlier erroneous release.

## Cross-check against other mirrors

| Mirror | File | SHA-256 | Verdict |
|---|---|---|---|
| ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge | `Training_data_uhi_index_2025-02-18.csv` | `c25be1da…a08a16fb` | **used** |
| DhanuRedd/EY-AI-challenge-2025 | `Training_data.csv` | `c25be1da…a08a16fb` | byte-identical — independent confirmation |
| pranamg/2025_EY_Open_Science_AI_Data_Challenge | `data/raw/Training_data_uhi_index.csv` | `e5955319…72a4fe59` | same 11,229 rows but **different content**; consistent with the superseded pre-correction release, so not used |
| Kaamil008/2025-EY-…-Cooling-Urban-Heat-Islands | — | — | no CSV files in the repo |
| Somnathab3/EYDS2025 | `Training_data.csv` (20.7 MB) | — | heavily feature-engineered derivative, not the raw challenge file |
| nlpguy2022/osdaic-2025 | — | — | only `Submission_template.csv` / predictions, no training data |

Two independently maintained mirrors producing the same SHA-256 is the strongest
provenance signal available without portal access.

## Validation checks passed

Run automatically by `scripts/fetch_dataset.py` before the file was accepted:

- [x] Parses as CSV with no corrupted rows or parse errors — 11,229 rows × 4 columns
- [x] Row count matches the documented 11,229 exactly (difference: 0)
- [x] Latitude column present — `Latitude`
- [x] Longitude column present — `Longitude`
- [x] UHI Index target column present — `UHI Index`
- [x] Datetime column present — `datetime`
- [x] Coordinates and target fully numeric, zero non-numeric cells
- [x] Bounding box lat [40.75879, 40.85950], lon [-73.99446, -73.87946] — inside the Bronx/Manhattan envelope
- [x] All timestamps parse: 2021-07-24 15:01 → 2021-07-24 15:59, matching the documented 24 July 2021 traverse

## Licence and attribution

**Stated by the mirror actually used:** nothing. The
`ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge` repository has **no LICENSE
file** and its README makes **no licence, attribution, or terms-of-use
statement** about the data. This is recorded as-is rather than assumed.

**Stated elsewhere, for reference only:** the
`pranamg/2025_EY_Open_Science_AI_Data_Challenge` README reproduces what appears
to be EY's official challenge terms-of-use section, which describes this
dataset as:

> - Description: Ground temperature data over New York City on July 24, 2021 (CSV format)
> - Contributors: Climate, Adaptation, Planning, Analytics (CAPA) Strategies
> - Data Host: Center for Open Science — <https://www.cos.io>
> - Terms of Use: <https://github.com/CenterForOpenScience/cos.io/blob/master/TERMS_OF_USE.md>
> - License: Apache 2.0 — <https://github.com/CenterForOpenScience/cos.io/blob/master/LICENSE>

That statement comes from a third-party mirror's README, **not** from the file's
own source and not verified against the EY portal directly. Treat it as a lead
to confirm, not as an established licence. Before any publication or
redistribution, the terms should be confirmed against the official EY challenge
portal.

## Attribution used in this project

Ground traverse temperature data collected by Climate, Adaptation, Planning,
Analytics (CAPA) Strategies for the 2025 EY Open Science AI & Data Challenge,
obtained via a public GitHub mirror (see URL above).
