<p align="center">
  <a href="https://giriworks.com/credit_risk"><img src="docs/images/banner.png" alt="Credit Portfolio Risk Intelligence: 2.26 million consumer loans"></a>
</p>

<p align="center">
  <a href="https://giriworks.com/credit_risk"><b>Open the live dashboard</b></a> ·
  <a href="reports/executive_credit_review.md">Read the report</a> ·
  <a href="docs/methodology.md">Methodology</a> ·
  <a href="https://giriworks.com/project/8">Project page</a>
</p>

<p align="center">
  <a href="https://github.com/giridhar1103/credit-portfolio-risk-intelligence/actions/workflows/ci.yml"><img src="https://github.com/giridhar1103/credit-portfolio-risk-intelligence/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
</p>

LendingClub published 2.26 million consumer loans issued from 2007 to 2018. This project uses them
to answer what a head of credit risk would ask: how many borrowers really default, whether the
interest covers the losses, and how much of the money still owed is likely to be lost.

Python and DuckDB turn the raw 1.7 GB file into small, checked tables. A React dashboard lets you
explore them.

## What the loans show

### The headline default rate is misleading

Count every finished loan and 19.98% defaulted. Count only loans that reached the end of their full
term and it is 14.87%. Defaults happen early and repayments finish late, so recent loans look worse
than they are.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/cohorts-dark.svg">
  <img src="docs/images/cohorts-light.svg" alt="Default rate of 36-month loans by issue year. From 2016 the rate among finished loans jumps to 19.8 percent while defaults so far are 14.3 percent of all loans issued.">
</picture>

That is not the whole 5.11 point gap. Sixty-month loans default more and take longer to finish, so
the second group has fewer of them. That accounts for 2.21 points.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/maturity-split-dark.svg">
  <img src="docs/images/maturity-split-light.svg" alt="The drop from 19.98 to 14.87 percent: 2.91 points from loans having time to finish and 2.21 points from fewer 60-month loans.">
</picture>

### Risky grades pay more, but losses take over half

Default runs from 5.5% in grade A to 37.4% in grade G. Interest is higher too, but from grade D down
about 60% of it goes to covering credit losses. Across all grades, $715.7M of loss used up 46% of
the $1.54B in interest.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/pricing-dark.svg">
  <img src="docs/images/pricing-light.svg" alt="Interest received and credit loss by grade. Loss uses 25 percent of interest in grade A and 62 percent in grade G.">
</picture>

### $9.51B was still owed, and 4% of it was late

Applying past default rates to the open loans gives $1.30B of expected loss. If defaults run 50%
higher, that becomes $1.94B. Setting default rates by loan term as well as grade raises the $1.30B
to $1.43B, because just over half the open balance is on 60-month loans.

### Default varies by state

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/states-dark.svg">
  <img src="docs/images/states-light.svg" alt="Tile map of default rate by state, from 10.0 percent in DC to 18.8 percent in Mississippi.">
</picture>

These are descriptions, not causes. States differ in loan grade, term and income.

## The dashboard

Move the stress slider and the expected loss updates straight away.

![Moving the default stress slider from 1.25x to 2x](docs/images/scenario-lab.gif)

| Overview | Segments |
| --- | --- |
| [![Dashboard overview](docs/images/dashboard-overview.png)](https://giriworks.com/credit_risk) | [![Segment explorer](docs/images/dashboard-segments.png)](https://giriworks.com/credit_risk) |

## How it works

```mermaid
flowchart LR
  A[LendingClub CSV<br>2.26M rows, 151 columns] --> B[Check file<br>and columns]
  B --> C[(DuckDB<br>one row per loan)]
  C --> D[Default and<br>issue year]
  C --> E[Interest<br>and loss]
  C --> F[Open balance and<br>expected loss]
  D & E & F --> G{Totals<br>match?}
  G -->|yes| H[CSV tables]
  G -->|yes| I[Report]
  G -->|yes| J[Dashboard data]
  G -->|no| K[Build stops]
```

The calculations are plain SQL in [`sql/`](sql). The dashboard reads one JSON file of totals, so it
needs no server and contains no loan records. Its React code is part of my website and is not in this
repo.

## Run it

You need Python 3.11 or newer and about 2 GB of disk space.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

./scripts/download_data.sh       # 1.7 GB, checksum verified
credit-risk validate-data
credit-risk build                # DuckDB tables and CSV files
credit-risk report               # reports/executive_credit_review.md
credit-risk export-web           # data/web/credit-risk-dashboard.json
python scripts/make_charts.py    # the charts on this page
```

The tests use a six-loan sample, so they run without the download:

```bash
pytest
```

## Limits

- The file has approved loans only. It says nothing about applicants who were turned down.
- Expected loss is a stress benchmark, not a forecast or an accounting estimate.
- Interest and loss are lifetime totals before funding and operating costs. They are not profit.
- Most loans issued from 2016 to 2018 were still running, so their default rates are not final.

## Data and links

- [LendingClub accepted loans, 2007 to 2018 Q4](https://huggingface.co/datasets/codesignal/lending-club-loan-accepted), marked CC0 by the host. Size and checksum are in [`data/source_manifest.json`](data/source_manifest.json).
- [Published tables](data/powerbi) and [how to use them in Power BI](powerbi/README.md)
- [Metric definitions](docs/metric_catalog.md)

Built by **Giridhar Achuthananda** · [giriworks.com](https://giriworks.com)
